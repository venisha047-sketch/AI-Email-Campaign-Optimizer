import json
import logging
import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Query

from database import get_db
from models import (
    OptimizationHistoryResponse,
    OptimizationRequest,
    OptimizationResult,
    UpdateActualsRequest,
    UpdateActualsResponse,
)
from services.analytics_service import get_baseline_metrics
from services.claude_service import ClaudeServiceError, claude_service


logger = logging.getLogger(__name__)
router = APIRouter()


def _percent_lift(new_value: float, baseline: float) -> str:
    return f"{round(new_value - baseline, 1):+}%"


def _serialize_optimization_row(row) -> dict:
    generated_subjects = json.loads(row["generated_subjects"])
    generated_bodies = json.loads(row["generated_bodies"])
    send_time = json.loads(row["send_time_recommendation"])
    predicted_metrics = json.loads(row["predicted_metrics"])
    return {
        "session_id": row["session_id"],
        "campaign_name": row["campaign_name"],
        "subject_lines": generated_subjects,
        "email_bodies": generated_bodies,
        "send_time": send_time,
        "predicted_metrics": predicted_metrics,
        "created_at": row["created_at"],
    }


def _to_float(val) -> float:
    return float(str(val).rstrip("%").strip())


@router.post("/generate", response_model=OptimizationResult)
def generate_optimization(payload: OptimizationRequest):
    try:
        baseline = get_baseline_metrics(payload.target_segment)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    try:
        subjects = claude_service.generate_subject_lines(
            segment=payload.target_segment,
            campaign_type=payload.campaign_type,
            campaign_goal=payload.campaign_goal,
            key_offer=payload.key_offer,
            tone=payload.tone,
            top_performing_subjects=baseline["historical_subjects"],
        )
        subject_lines = []
        for idx, item in enumerate(subjects[:5], start=1):
            subject = str(item["subject"]).strip()
            subject_lines.append(
                {
                    "subject": subject,
                    "predicted_open_rate": round(_to_float(item["predicted_open_rate"]), 1),
                    "character_count": len(subject),
                    "tone_match": str(item["tone_match"]).strip(),
                    "power_words": [str(word) for word in item.get("power_words", [])],
                    "rank": idx,
                }
            )
        email_bodies = claude_service.generate_email_bodies(
            segment=payload.target_segment,
            campaign_type=payload.campaign_type,
            campaign_goal=payload.campaign_goal,
            key_offer=payload.key_offer,
        )
        send_time = claude_service.analyze_send_time(
            segment=payload.target_segment,
            campaign_type=payload.campaign_type,
            historical_performance=baseline["historical_send_times"],
        )
    except ClaudeServiceError as exc:
        status_code = 401 if "configuration" in str(exc).lower() else 503
        raise HTTPException(status_code=status_code, detail=str(exc)) from exc

    best_subject = max(subject_lines, key=lambda item: item["predicted_open_rate"])
    best_body = max(email_bodies.values(), key=lambda item: _to_float(item["predicted_ctr"]))
    predicted_open_rate = round(_to_float(best_subject["predicted_open_rate"]), 1)
    predicted_ctr = round(_to_float(best_body["predicted_ctr"]), 1)
    predicted_metrics = {
        "predicted_open_rate": predicted_open_rate,
        "predicted_ctr": predicted_ctr,
        "predicted_opens": round((predicted_open_rate / 100) * payload.recipient_count),
        "predicted_clicks": round((predicted_ctr / 100) * payload.recipient_count),
        "baseline_open_rate": baseline["open_rate"],
        "baseline_ctr": baseline["ctr"],
        "lift_open_rate": _percent_lift(predicted_open_rate, baseline["open_rate"]),
        "lift_ctr": _percent_lift(predicted_ctr, baseline["ctr"]),
        "segment_avg_open_rate": baseline["open_rate"],
    }
    session_id = f"opt_{secrets.token_urlsafe(6).replace('-', '').replace('_', '')[:10]}"
    created_at = datetime.now(timezone.utc).isoformat()
    with get_db() as conn:
        conn.execute(
            """
            INSERT INTO optimizations (
                session_id, campaign_name, target_segment, campaign_type, campaign_goal,
                key_offer, tone, recipient_count, generated_subjects, generated_bodies,
                send_time_recommendation, predicted_metrics
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                session_id,
                payload.campaign_name,
                payload.target_segment,
                payload.campaign_type,
                payload.campaign_goal,
                payload.key_offer,
                payload.tone,
                payload.recipient_count,
                json.dumps(subject_lines),
                json.dumps(email_bodies),
                json.dumps(send_time),
                json.dumps(predicted_metrics),
            ),
        )
        row = conn.execute("SELECT * FROM optimizations WHERE session_id = ?", (session_id,)).fetchone()
    result = _serialize_optimization_row(row)
    result["created_at"] = created_at
    return result


@router.get("/history", response_model=OptimizationHistoryResponse)
def history(limit: int = Query(default=50, ge=1, le=200), offset: int = Query(default=0, ge=0)):
    with get_db() as conn:
        total = conn.execute("SELECT COUNT(*) FROM optimizations").fetchone()[0]
        rows = conn.execute(
            """
            SELECT session_id, campaign_name, target_segment, campaign_type, predicted_metrics, actual_open_rate, created_at
            FROM optimizations
            ORDER BY created_at DESC
            LIMIT ? OFFSET ?
            """,
            (limit, offset),
        ).fetchall()
    return {
        "optimizations": [
            {
                "session_id": row["session_id"],
                "campaign_name": row["campaign_name"],
                "target_segment": row["target_segment"],
                "campaign_type": row["campaign_type"],
                "predicted_open_rate": json.loads(row["predicted_metrics"])["predicted_open_rate"],
                "actual_open_rate": row["actual_open_rate"],
                "created_at": row["created_at"],
            }
            for row in rows
        ],
        "total": total,
    }


@router.get("/{session_id}", response_model=OptimizationResult)
def get_optimization(session_id: str):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM optimizations WHERE session_id = ?", (session_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Optimization not found.")
    return _serialize_optimization_row(row)


@router.post("/update-actuals", response_model=UpdateActualsResponse)
def update_actuals(payload: UpdateActualsRequest):
    with get_db() as conn:
        row = conn.execute(
            "SELECT predicted_metrics FROM optimizations WHERE session_id = ?",
            (payload.session_id,),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Optimization not found.")
        conn.execute(
            "UPDATE optimizations SET actual_open_rate = ?, actual_ctr = ? WHERE session_id = ?",
            (payload.actual_open_rate, payload.actual_ctr, payload.session_id),
        )
    predicted_metrics = json.loads(row["predicted_metrics"])
    return {
        "success": True,
        "accuracy": {
            "open_rate_predicted": predicted_metrics["predicted_open_rate"],
            "open_rate_actual": payload.actual_open_rate,
            "open_rate_error_pct": round(abs(predicted_metrics["predicted_open_rate"] - payload.actual_open_rate) / max(payload.actual_open_rate, 0.1) * 100, 2),
            "ctr_predicted": predicted_metrics["predicted_ctr"],
            "ctr_actual": payload.actual_ctr,
            "ctr_error_pct": round(abs(predicted_metrics["predicted_ctr"] - payload.actual_ctr) / max(payload.actual_ctr, 0.1) * 100, 2),
        },
    }

