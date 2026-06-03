from typing import Optional

from fastapi import APIRouter, Query

from models import DashboardSummary, HeatmapResponse, SegmentBreakdownResponse, TrendsResponse
from services.analytics_service import get_segment_breakdown, get_send_time_heatmap, get_summary, get_trends


router = APIRouter()


@router.get("/summary", response_model=DashboardSummary)
def summary():
    return get_summary()


@router.get("/segment-breakdown", response_model=SegmentBreakdownResponse)
def segment_breakdown():
    return get_segment_breakdown()


@router.get("/send-time-heatmap", response_model=HeatmapResponse)
def send_time_heatmap(segment: Optional[str] = Query(default=None)):
    return get_send_time_heatmap(segment)


@router.get("/trends", response_model=TrendsResponse)
def trends():
    return get_trends()
