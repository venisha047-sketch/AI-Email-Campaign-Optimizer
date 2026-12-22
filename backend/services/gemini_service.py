from __future__ import annotations

import hashlib
import json
import logging
import os
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from google import genai
from google.genai import types as genai_types

from pydantic import ValidationError

from database import get_db
from services.gemini_responses import validate_response


logger = logging.getLogger(__name__)
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")
CACHE_TTL_HOURS = 72


class GeminiServiceError(Exception):
    pass


class GeminiService:
    def __init__(self) -> None:
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.client: Optional[genai.Client] = genai.Client(api_key=self.api_key) if self.api_key else None

    def _cache_key(self, action: str, payload: Dict[str, Any]) -> str:
        serialized = json.dumps({"action": action, "payload": payload}, sort_keys=True)
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    def _get_cache(self, cache_key: str) -> Optional[Any]:
        with get_db() as conn:
            row = conn.execute(
                """
                SELECT response_data FROM ai_cache
                WHERE cache_key = ?
                AND (expires_at IS NULL OR expires_at > CURRENT_TIMESTAMP)
                """,
                (cache_key,),
            ).fetchone()
        return json.loads(row["response_data"]) if row else None

    def _set_cache(self, cache_key: str, response_data: Any) -> None:
        expires_at = (datetime.now(timezone.utc) + timedelta(hours=CACHE_TTL_HOURS)).strftime("%Y-%m-%d %H:%M:%S")
        with get_db() as conn:
            conn.execute(
                """
                INSERT INTO ai_cache (cache_key, response_data, expires_at)
                VALUES (?, ?, ?)
                ON CONFLICT(cache_key) DO UPDATE SET
                  response_data = excluded.response_data,
                  created_at = CURRENT_TIMESTAMP,
                  expires_at = excluded.expires_at
                """,
                (cache_key, json.dumps(response_data), expires_at),
            )

    def _ensure_client(self) -> None:
        if self.client is None:
            api_key = os.getenv("GEMINI_API_KEY", "").strip()
            if api_key:
                self.client = genai.Client(api_key=api_key)

    def _request_json(self, action: str, prompt: str, payload: Dict[str, Any]) -> Any:
        self._ensure_client()
        cache_key = self._cache_key(action, payload)
        try:
            cached = self._get_cache(cache_key)
            if cached is not None:
                return validate_response(action, cached)
        except (json.JSONDecodeError, ValidationError):
            logger.warning("Ignoring invalid cached Gemini response for %s", action)
        if not self.client:
            raise GeminiServiceError("AI service configuration error. Add GEMINI_API_KEY to your environment.")
        last_error: Optional[Exception] = None
        for attempt in range(2):
            try:
                response = self.client.models.generate_content(
                    model=MODEL,
                    contents=prompt,
                    config=genai_types.GenerateContentConfig(
                        temperature=0.7,
                        response_mime_type="application/json",
                    ),
                )
                response_text = response.text.strip()
                if response_text.startswith("```"):
                    lines = response_text.splitlines()
                    response_text = "\n".join(
                        line for line in lines if not line.startswith("```")
                    ).strip()
                parsed = validate_response(action, json.loads(response_text))
                self._set_cache(cache_key, parsed)
                return parsed
            except json.JSONDecodeError as exc:
                last_error = exc
                logger.warning("Malformed Gemini JSON on attempt %s for %s", attempt + 1, action)
            except ValidationError as exc:
                logger.warning("Invalid Gemini response fields for %s", action)
                raise GeminiServiceError("AI response did not match the required format.") from exc
            except Exception as exc:
                logger.exception("Gemini request failed for %s", action)
                raise GeminiServiceError("AI service temporarily unavailable. Try again in a moment.") from exc
        raise GeminiServiceError("AI response was malformed after retry.") from last_error

    def generate_subject_lines(
        self,
        *,
        segment: str,
        campaign_type: str,
        campaign_goal: str,
        key_offer: str,
        tone: str,
        top_performing_subjects: List[str],
    ) -> List[Dict[str, Any]]:
        top_subjects_text = "\n".join(f"- {subject}" for subject in top_performing_subjects[:10])
        prompt = f"""You are an expert email marketer with 15 years of experience.

CONTEXT:
- Target Audience: {segment}
- Campaign Type: {campaign_type}
- Campaign Goal: {campaign_goal}
- Key Offer: {key_offer}
- Desired Tone: {tone}

TOP PERFORMING SUBJECT LINES:
{top_subjects_text}

TASK:
Generate exactly 5 unique subject lines. Respond with a JSON array only.
Each item must include subject, predicted_open_rate (0-100), tone_match (string), and power_words (string array).
Keep subject lines between 35 and 65 characters, avoid spam phrasing, and rank best to worst.
"""
        payload = {
            "segment": segment,
            "campaign_type": campaign_type,
            "campaign_goal": campaign_goal,
            "key_offer": key_offer,
            "tone": tone,
            "top_subjects": top_performing_subjects[:10],
        }
        return self._request_json("subject_lines", prompt, payload)

    def generate_email_bodies(
        self,
        *,
        segment: str,
        campaign_type: str,
        campaign_goal: str,
        key_offer: str,
    ) -> Dict[str, Any]:
        prompt = f"""You are an expert email copywriter.

Write 3 email body variations for this campaign:
- Audience: {segment}
- Type: {campaign_type}
- Goal: {campaign_goal}
- Offer: {key_offer}

Return JSON only with keys casual, professional, urgent.
Each variation must include subject_complement, body, cta, word_count, predicted_ctr.
Keep each body between 120 and 180 words.
"""
        payload = {
            "segment": segment,
            "campaign_type": campaign_type,
            "campaign_goal": campaign_goal,
            "key_offer": key_offer,
        }
        return self._request_json("email_bodies", prompt, payload)

    def analyze_send_time(
        self,
        *,
        segment: str,
        campaign_type: str,
        historical_performance: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        data_text = "\n".join(
            f"Day: {item['day']}, Hour: {item['hour']}, Open Rate: {item['open_rate']:.1f}%"
            for item in historical_performance[:20]
        )
        prompt = f"""You are a data analyst specializing in email marketing optimization.

Analyze this historical data for {segment} customers and {campaign_type} campaigns:
{data_text}

Return JSON only with:
best_hour, best_hour_display, best_day, confidence_pct, predicted_open_rate_lift,
reasoning, alternative_times, timezone_note.
Use integer hours (0-23), integer confidence percentages (0-100), and a string
for predicted_open_rate_lift such as "+2.5%". Return exactly 2 alternative_times
objects with hour, hour_display, day, and confidence_pct.
"""
        payload = {
            "segment": segment,
            "campaign_type": campaign_type,
            "historical_performance": historical_performance[:20],
        }
        return self._request_json("send_time", prompt, payload)


gemini_service = GeminiService()
