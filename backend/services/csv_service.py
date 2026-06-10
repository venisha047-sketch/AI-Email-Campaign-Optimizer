from __future__ import annotations

import csv
import io
import logging
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from database import get_db
from services.analytics_service import refresh_segment_stats


logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = [
    "campaign_name",
    "sent_date",
    "subject_line",
    "recipient_count",
    "open_count",
    "click_count",
    "send_hour",
    "send_day_of_week",
    "audience_segment",
]
OPTIONAL_COLUMNS = ["conversion_count", "campaign_type"]
MAX_UPLOAD_SIZE_BYTES = 5 * 1024 * 1024
MAX_CAMPAIGNS_PER_UPLOAD = 500
ALLOWED_MIME_TYPES = {"text/csv", "application/vnd.ms-excel", "application/csv", "text/plain"}
ALLOWED_EXTENSIONS = {".csv"}


class CSVValidationError(Exception):
    def __init__(self, message: str, detail: Optional[str] = None):
        super().__init__(message)
        self.message = message
        self.detail = detail


@dataclass
class UploadSummary:
    campaigns_added: int
    date_from: Optional[str]
    date_to: Optional[str]
    segments_found: List[str]
    duplicates_skipped: int
    errors: List[str]


def _parse_sent_date(value: str) -> str:
    raw = str(value).strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(raw, fmt).date().isoformat()
        except ValueError:
            continue
    return datetime.fromisoformat(raw).date().isoformat()


def _read_csv_rows(file_bytes: bytes) -> List[Dict[str, str]]:
    text = file_bytes.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise CSVValidationError("Invalid CSV format", "CSV header row is missing.")
    rows = [dict(row) for row in reader if any(str(value).strip() for value in row.values())]
    return rows


def _validate_rows(rows: List[Dict[str, str]]) -> List[Dict[str, str]]:
    if not rows:
        raise CSVValidationError(
            "CSV file is empty.",
            "Upload a file with at least 5 campaigns.",
        )
    if len(rows) > MAX_CAMPAIGNS_PER_UPLOAD:
        raise CSVValidationError(
            "Too many campaigns in one upload.",
            f"Maximum allowed is {MAX_CAMPAIGNS_PER_UPLOAD}.",
        )
    columns = set(rows[0].keys())
    missing = [column for column in REQUIRED_COLUMNS if column not in columns]
    if missing:
        raise CSVValidationError(
            "Invalid CSV format",
            f"Missing required columns: {', '.join(missing)}",
        )
    return rows


def _prepare_row(row: Dict[str, str]) -> tuple:
    recipient_count = int(row["recipient_count"])
    open_count = int(row["open_count"])
    click_count = int(row["click_count"])
    conversion_count = int(row.get("conversion_count") or 0)
    sent_date = _parse_sent_date(row["sent_date"])
    send_hour = int(row["send_hour"])
    if send_hour < 0 or send_hour > 23:
        raise ValueError("send_hour must be between 0 and 23")
    audience_segment = str(row["audience_segment"]).strip() or "General"
    campaign_type = str(row.get("campaign_type") or "Promotional").strip() or "Promotional"
    open_rate = round((open_count / recipient_count) * 100, 2) if recipient_count else 0.0
    ctr = round((click_count / recipient_count) * 100, 2) if recipient_count else 0.0
    conversion_rate = round((conversion_count / recipient_count) * 100, 2) if recipient_count else 0.0
    return (
        str(row["campaign_name"]).strip(),
        sent_date,
        str(row["subject_line"]).strip(),
        recipient_count,
        open_count,
        click_count,
        conversion_count,
        send_hour,
        str(row["send_day_of_week"]).strip(),
        audience_segment,
        campaign_type,
        open_rate,
        ctr,
        conversion_rate,
    )


def import_campaign_rows(rows: List[Dict[str, str]]) -> UploadSummary:
    validated_rows = _validate_rows(rows)
    rows_to_insert: List[tuple] = []
    errors: List[str] = []
    for index, row in enumerate(validated_rows):
        try:
            rows_to_insert.append(_prepare_row(row))
        except Exception as exc:
            logger.warning("Skipping malformed CSV row %s: %s", index, exc)
            errors.append(f"Skipped row {index + 2}: {exc}")
    if not rows_to_insert:
        raise CSVValidationError("No valid campaign rows found.", "Every row failed validation.")
    duplicates = 0
    added = 0
    with get_db() as conn:
        existing_keys = {
            (
                row["campaign_name"],
                row["sent_date"],
                row["subject_line"],
                row["audience_segment"],
            )
            for row in conn.execute(
                "SELECT campaign_name, sent_date, subject_line, audience_segment FROM campaigns"
            ).fetchall()
        }
        for row in rows_to_insert:
            row_key = (row[0], row[1], row[2], row[9])
            if row_key in existing_keys:
                duplicates += 1
                continue
            conn.execute(
                """
                INSERT INTO campaigns (
                    campaign_name, sent_date, subject_line, recipient_count,
                    open_count, click_count, conversion_count, send_hour,
                    send_day_of_week, audience_segment, campaign_type,
                    open_rate, click_through_rate, conversion_rate
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                row,
            )
            added += 1
            existing_keys.add(row_key)
    refresh_segment_stats()
    dates = sorted({row[1] for row in rows_to_insert})
    segments = sorted({row[9] for row in rows_to_insert})
    return UploadSummary(
        campaigns_added=added,
        date_from=dates[0] if dates else None,
        date_to=dates[-1] if dates else None,
        segments_found=segments,
        duplicates_skipped=duplicates,
        errors=errors,
    )


def parse_upload_bytes(file_bytes: bytes, filename: str, content_type: Optional[str]) -> UploadSummary:
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise CSVValidationError("Invalid CSV format", "Only .csv files are supported.")
    if content_type and content_type not in ALLOWED_MIME_TYPES:
        raise CSVValidationError("Invalid CSV format", f"Unsupported MIME type: {content_type}")
    if len(file_bytes) > MAX_UPLOAD_SIZE_BYTES:
        raise CSVValidationError("Upload too large.", "Maximum upload size is 5 MB.")
    try:
        rows = _read_csv_rows(file_bytes)
    except CSVValidationError:
        raise
    except Exception as exc:
        raise CSVValidationError("Invalid CSV format", str(exc)) from exc
    return import_campaign_rows(rows)


def load_sample_data() -> UploadSummary:
    sample_path = Path(__file__).resolve().parent.parent / "data" / "sample_campaigns.csv"
    rows = _read_csv_rows(sample_path.read_bytes())
    return import_campaign_rows(rows)
