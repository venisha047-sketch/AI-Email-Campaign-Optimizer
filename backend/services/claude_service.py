from __future__ import annotations

import hashlib
import json
import logging
import os
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

import anthropic

from database import get_db


logger = logging.getLogger(__name__)
MODEL = os.getenv("CLAUDE_MODEL", "claude-3-5-sonnet-20241022")
CACHE_TTL_HOURS = 72


class ClaudeServiceError(Exception):
    pass


class ClaudeService:
    def __init__(self) -> None:
        self.api_key = os.getenv("ANTHROPIC_API_KEY", "").strip()
        self.client = anthropic.Anthropic(api_key=self.api_key) if self.api_key else None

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

    def _request_json(self, action: str, prompt: str, payload: Dict[str, Any], max_tokens: int) -> Any:
        cache_key = self._cache_key(action, payload)
        cached = self._get_cache(cache_key)
        if cached is not None:
            return cached
        if not self.client:
            raise ClaudeServiceError("AI service configuration error. Contact support.")
        last_error: Optional[Exception] = None
        for attempt in range(2):
            try:
                message = self.client.messages.create(
                    model=MODEL,
                    max_tokens=max_tokens,
                    messages=[{"role": "user", "content": prompt}],
                )
                response_text = "".join(
                    block.text for block in message.content if getattr(block, "type", None) == "text"
                )
                parsed = json.loads(response_text)
                self._set_cache(cache_key, parsed)
                return parsed
            except json.JSONDecodeError as exc:
                last_error = exc
                logger.warning("Malformed Claude JSON on attempt %s for %s", attempt + 1, action)
            except Exception as exc:
                logger.exception("Claude request failed for %s", action)
                raise ClaudeServiceError("AI service temporarily unavailable. Try again in a moment.") from exc
        raise ClaudeServiceError("AI response was malformed after retry.") from last_error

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
Each item must include subject, predicted_open_rate, tone_match, and power_words.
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
        return self._request_json("subject_lines", prompt, payload, 1200)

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
        return self._request_json("email_bodies", prompt, payload, 2200)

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
alternative_times must contain exactly 2 entries.
"""
        payload = {
            "segment": segment,
            "campaign_type": campaign_type,
            "historical_performance": historical_performance[:20],
        }
        return self._request_json("send_time", prompt, payload, 900)


claude_service = ClaudeService()
