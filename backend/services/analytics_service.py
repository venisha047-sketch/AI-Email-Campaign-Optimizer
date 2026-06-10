from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from statistics import mean
from typing import Dict, List, Optional, Tuple

from database import get_db


DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
STOP_WORDS = {
    "the", "and", "for", "with", "your", "from", "this", "that", "only", "here",
    "just", "into", "have", "will", "back", "sale", "shop", "today", "new", "our",
}


def _safe_rate(numerator: float, denominator: float) -> float:
    if denominator <= 0:
        return 0.0
    return round((numerator / denominator) * 100, 2)


def _month_key(sent_date) -> str:
    if sent_date is None:
        raise ValueError("sent_date is required")
    if hasattr(sent_date, "strftime"):
        return sent_date.strftime("%Y-%m")
    return datetime.fromisoformat(str(sent_date)).strftime("%Y-%m")


def _hour_display(hour: Optional[int]) -> str:
    if hour is None:
        return "N/A"
    suffix = "AM" if hour < 12 else "PM"
    display_hour = hour % 12 or 12
    return f"{display_hour}:00 {suffix}"


def _fetch_campaign_rows(where_clause: str = "", params: tuple = ()) -> List[dict]:
    query = f"SELECT * FROM campaigns {where_clause}"
    with get_db() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def list_campaigns(
    segment: Optional[str],
    campaign_type: Optional[str],
    limit: int,
    offset: int,
    sort_by: str,
    sort_dir: str,
    search: Optional[str],
) -> Tuple[List[dict], int]:
    allowed_sort = {
        "sent_date", "open_rate", "click_through_rate", "conversion_rate", "campaign_name", "created_at"
    }
    sort_column = sort_by if sort_by in allowed_sort else "sent_date"
    direction = "DESC" if sort_dir.lower() == "desc" else "ASC"
    clauses: List[str] = []
    params: List[object] = []
    if segment:
        clauses.append("audience_segment = ?")
        params.append(segment)
    if campaign_type:
        clauses.append("campaign_type = ?")
        params.append(campaign_type)
    if search:
        clauses.append("(campaign_name LIKE ? OR subject_line LIKE ?)")
        like_value = f"%{search}%"
        params.extend([like_value, like_value])
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    with get_db() as conn:
        total = conn.execute(f"SELECT COUNT(*) FROM campaigns {where}", tuple(params)).fetchone()[0]
        rows = conn.execute(
            f"SELECT * FROM campaigns {where} ORDER BY {sort_column} {direction} LIMIT ? OFFSET ?",
            tuple(params + [limit, offset]),
        ).fetchall()
    return [dict(row) for row in rows], total


def get_summary() -> dict:
    rows = _fetch_campaign_rows()
    if not rows:
        return {
            "total_campaigns": 0,
            "total_emails_sent": 0,
            "avg_open_rate": 0.0,
            "avg_ctr": 0.0,
            "avg_conversion_rate": 0.0,
            "best_segment": {"name": "N/A", "avg_open_rate": 0.0},
            "best_performing_campaign": {"name": "N/A", "open_rate": 0.0},
            "best_send_time": {"hour": None, "hour_display": "N/A", "day": None},
            "trend": {"direction": "stable", "change_pct": 0.0, "period": "last_3_months"},
        }
    total_campaigns = len(rows)
    total_emails_sent = sum(row["recipient_count"] for row in rows)
    avg_open_rate = round(mean(row["open_rate"] for row in rows), 2)
    avg_ctr = round(mean(row["click_through_rate"] for row in rows), 2)
    avg_conversion_rate = round(mean(row["conversion_rate"] for row in rows), 2)

    segment_groups: Dict[str, List[dict]] = defaultdict(list)
    send_time_groups: Dict[Tuple[str, int], List[float]] = defaultdict(list)
    monthly_groups: Dict[str, List[float]] = defaultdict(list)
    best_campaign = max(rows, key=lambda row: row["open_rate"])
    for row in rows:
        segment_groups[row["audience_segment"]].append(row)
        if row["send_day_of_week"] is not None and row["send_hour"] is not None:
            send_time_groups[(row["send_day_of_week"], row["send_hour"])].append(row["open_rate"])
        if row["sent_date"]:
            month_key = _month_key(row["sent_date"])
            monthly_groups[month_key].append(row["open_rate"])

    best_segment_name, best_segment_rows = max(
        segment_groups.items(),
        key=lambda item: mean(row["open_rate"] for row in item[1]),
    )
    peak_day, peak_hour = (None, None)
    peak_rate = 0.0
    if send_time_groups:
        (peak_day, peak_hour), open_rates = max(send_time_groups.items(), key=lambda item: mean(item[1]))
        peak_rate = round(mean(open_rates), 2)

    sorted_months = sorted(monthly_groups)
    change_pct = 0.0
    direction = "stable"
    if len(sorted_months) >= 2:
        recent = [mean(monthly_groups[m]) for m in sorted_months[-3:]]
        prior = [mean(monthly_groups[m]) for m in sorted_months[-6:-3]] or recent[:-1]
        if prior:
            recent_avg = mean(recent)
            prior_avg = mean(prior)
            if prior_avg:
                change_pct = round(((recent_avg - prior_avg) / prior_avg) * 100, 2)
            if change_pct > 0.5:
                direction = "improving"
            elif change_pct < -0.5:
                direction = "declining"

    return {
        "total_campaigns": total_campaigns,
        "total_emails_sent": total_emails_sent,
        "avg_open_rate": avg_open_rate,
        "avg_ctr": avg_ctr,
        "avg_conversion_rate": avg_conversion_rate,
        "best_segment": {
            "name": best_segment_name,
            "avg_open_rate": round(mean(row["open_rate"] for row in best_segment_rows), 2),
        },
        "best_performing_campaign": {
            "name": best_campaign["campaign_name"],
            "open_rate": round(best_campaign["open_rate"], 2),
        },
        "best_send_time": {
            "hour": peak_hour,
            "hour_display": _hour_display(peak_hour),
            "day": peak_day,
        },
        "trend": {
            "direction": direction,
            "change_pct": change_pct,
            "period": "last_3_months",
        },
    }


def refresh_segment_stats() -> None:
    rows = _fetch_campaign_rows()
    grouped: Dict[str, List[dict]] = defaultdict(list)
    for row in rows:
        grouped[row["audience_segment"]].append(row)
    with get_db() as conn:
        conn.execute("DELETE FROM segment_stats")
        for segment, segment_rows in grouped.items():
            by_slot: Dict[Tuple[str, int], List[float]] = defaultdict(list)
            keywords: Counter[str] = Counter()
            for row in segment_rows:
                if row["send_day_of_week"] is not None and row["send_hour"] is not None:
                    by_slot[(row["send_day_of_week"], row["send_hour"])].append(row["open_rate"])
                for word in re.findall(r"[A-Za-z']+", row["subject_line"].lower()):
                    if len(word) > 2 and word not in STOP_WORDS:
                        keywords[word] += 1
            best_day = None
            best_hour = None
            if by_slot:
                (best_day, best_hour), _ = max(by_slot.items(), key=lambda item: mean(item[1]))
            conn.execute(
                """
                INSERT INTO segment_stats (
                    segment, campaign_count, avg_open_rate, avg_ctr,
                    best_send_hour, best_send_day, top_subject_keywords, last_updated
                ) VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                """,
                (
                    segment,
                    len(segment_rows),
                    round(mean(row["open_rate"] for row in segment_rows), 2),
                    round(mean(row["click_through_rate"] for row in segment_rows), 2),
                    best_hour,
                    best_day,
                    json.dumps([word for word, _ in keywords.most_common(4)]),
                ),
            )


def get_segment_breakdown() -> dict:
    refresh_segment_stats()
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM segment_stats ORDER BY avg_open_rate DESC, campaign_count DESC"
        ).fetchall()
    return {
        "segments": [
            {
                "segment": row["segment"],
                "campaign_count": row["campaign_count"],
                "avg_open_rate": round(row["avg_open_rate"], 2),
                "avg_ctr": round(row["avg_ctr"], 2),
                "best_send_hour": row["best_send_hour"],
                "best_send_day": row["best_send_day"],
                "top_subject_keywords": json.loads(row["top_subject_keywords"] or "[]"),
            }
            for row in rows
        ]
    }


def get_send_time_heatmap(segment: Optional[str] = None) -> dict:
    rows = _fetch_campaign_rows(
        "WHERE audience_segment = ?" if segment else "",
        (segment,) if segment else (),
    )
    grouped: Dict[Tuple[str, int], List[dict]] = defaultdict(list)
    for row in rows:
        if row["send_day_of_week"] is None or row["send_hour"] is None:
            continue
        grouped[(row["send_day_of_week"], row["send_hour"])].append(row)
    heatmap = []
    peak = {"day": None, "hour": None, "avg_open_rate": 0.0}
    for day in DAY_ORDER:
        for hour in range(24):
            bucket = grouped.get((day, hour))
            if not bucket:
                continue
            avg_open_rate = round(mean(item["open_rate"] for item in bucket), 2)
            entry = {
                "day": day,
                "hour": hour,
                "avg_open_rate": avg_open_rate,
                "campaign_count": len(bucket),
            }
            heatmap.append(entry)
            if avg_open_rate > peak["avg_open_rate"]:
                peak = {"day": day, "hour": hour, "avg_open_rate": avg_open_rate}
    heatmap.sort(key=lambda item: (DAY_ORDER.index(item["day"]), item["hour"]))
    return {"heatmap": heatmap, "peak_time": peak}


def get_trends() -> dict:
    rows = _fetch_campaign_rows()
    monthly_segment: Dict[str, Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        if not row["sent_date"]:
            continue
        month_key = _month_key(row["sent_date"])
        monthly_segment[month_key][row["audience_segment"]].append(row["open_rate"])
    trends = []
    for month_key in sorted(monthly_segment):
        segment_values = monthly_segment[month_key]
        trends.append(
            {
                "month": month_key,
                "Premium": round(mean(segment_values.get("Premium", [0])), 2) if segment_values.get("Premium") else 0,
                "Standard": round(mean(segment_values.get("Standard", [0])), 2) if segment_values.get("Standard") else 0,
                "Free": round(mean(segment_values.get("Free", [0])), 2) if segment_values.get("Free") else 0,
            }
        )
    return {"trends": trends}


def get_baseline_metrics(segment: str) -> dict:
    where = ""
    params: tuple = ()
    if segment != "All Segments":
        where = "WHERE audience_segment = ?"
        params = (segment,)
    rows = _fetch_campaign_rows(where, params)
    if not rows:
        raise ValueError(f"No campaigns found for {segment} segment. Upload more data.")
    return {
        "open_rate": round(mean(row["open_rate"] for row in rows), 2),
        "ctr": round(mean(row["click_through_rate"] for row in rows), 2),
        "historical_subjects": [row["subject_line"] for row in sorted(rows, key=lambda item: item["open_rate"], reverse=True)],
        "historical_send_times": [
            {"day": row["send_day_of_week"], "hour": row["send_hour"], "open_rate": row["open_rate"]}
            for row in rows
            if row["send_day_of_week"] is not None and row["send_hour"] is not None
        ],
        "campaign_count": len(rows),
    }
