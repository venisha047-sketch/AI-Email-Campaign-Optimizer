import logging
from typing import Optional

from fastapi import APIRouter, File, HTTPException, Query, UploadFile

from models import CampaignListResponse, UploadSuccessResponse
from services.analytics_service import list_campaigns
from services.csv_service import CSVValidationError, REQUIRED_COLUMNS, load_sample_data, parse_upload_bytes


logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/upload", response_model=UploadSuccessResponse)
async def upload_campaigns(file: UploadFile = File(...)):
    try:
        file_bytes = await file.read()
        summary = parse_upload_bytes(file_bytes, file.filename or "upload.csv", file.content_type)
        return {
            "success": True,
            "campaigns_added": summary.campaigns_added,
            "date_range": {"from": summary.date_from, "to": summary.date_to},
            "segments_found": summary.segments_found,
            "duplicates_skipped": summary.duplicates_skipped,
            "errors": summary.errors,
        }
    except CSVValidationError as exc:
        raise HTTPException(
            status_code=400,
            detail={
                "success": False,
                "error": exc.message,
                "detail": exc.detail,
                "required_columns": REQUIRED_COLUMNS,
            },
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected upload failure")
        raise HTTPException(
            status_code=500,
            detail={"success": False, "error": "Failed to process upload.", "detail": str(exc)},
        ) from exc


@router.post("/load-sample", response_model=UploadSuccessResponse)
def load_sample_campaigns():
    try:
        summary = load_sample_data()
        return {
            "success": True,
            "campaigns_added": summary.campaigns_added,
            "date_range": {"from": summary.date_from, "to": summary.date_to},
            "segments_found": summary.segments_found,
            "duplicates_skipped": summary.duplicates_skipped,
            "errors": summary.errors,
        }
    except CSVValidationError as exc:
        raise HTTPException(status_code=400, detail={"success": False, "error": exc.message, "detail": exc.detail}) from exc
    except Exception as exc:
        logger.exception("Unexpected sample load failure")
        raise HTTPException(status_code=500, detail={"success": False, "error": "Failed to load sample data."}) from exc


@router.get("", response_model=CampaignListResponse)
def get_campaigns(
    segment: Optional[str] = Query(default=None),
    campaign_type: Optional[str] = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    sort_by: str = Query(default="sent_date"),
    sort_dir: str = Query(default="desc"),
    search: Optional[str] = Query(default=None),
):
    rows, total = list_campaigns(segment, campaign_type, limit, offset, sort_by, sort_dir, search)
    page = (offset // limit) + 1
    return {"campaigns": rows, "total": total, "page": page, "per_page": limit}
