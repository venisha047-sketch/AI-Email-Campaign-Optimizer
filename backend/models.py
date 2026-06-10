from __future__ import annotations

from datetime import date, datetime
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, Field, field_validator


Segment = Literal["Premium", "Standard", "Free", "All Segments"]
CampaignType = Literal["Promotional", "Newsletter", "Product Update", "Re-engagement", "Sales"]
Tone = Literal["Casual", "Professional", "Urgent", "Storytelling"]


class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    detail: Optional[str] = None


class UploadSuccessResponse(BaseModel):
    success: bool = True
    campaigns_added: int
    date_range: Dict[str, Optional[str]]
    segments_found: List[str]
    duplicates_skipped: int
    errors: List[str]


class CampaignRecord(BaseModel):
    id: int
    campaign_name: str
    sent_date: Optional[date]
    subject_line: str
    recipient_count: int
    open_count: int
    click_count: int
    conversion_count: int
    open_rate: float
    click_through_rate: float
    conversion_rate: float
    send_hour: Optional[int]
    send_day_of_week: Optional[str]
    audience_segment: str
    campaign_type: str
    created_at: datetime


class CampaignListResponse(BaseModel):
    campaigns: List[CampaignRecord]
    total: int
    page: int
    per_page: int


class SummaryBestSegment(BaseModel):
    name: str
    avg_open_rate: float


class BestCampaign(BaseModel):
    name: str
    open_rate: float


class BestSendTime(BaseModel):
    hour: Optional[int]
    hour_display: str
    day: Optional[str]


class TrendSummary(BaseModel):
    direction: str
    change_pct: float
    period: str


class DashboardSummary(BaseModel):
    total_campaigns: int
    total_emails_sent: int
    avg_open_rate: float
    avg_ctr: float
    avg_conversion_rate: float
    best_segment: SummaryBestSegment
    best_performing_campaign: BestCampaign
    best_send_time: BestSendTime
    trend: TrendSummary


class SegmentBreakdownEntry(BaseModel):
    segment: str
    campaign_count: int
    avg_open_rate: float
    avg_ctr: float
    best_send_hour: Optional[int]
    best_send_day: Optional[str]
    top_subject_keywords: List[str]


class SegmentBreakdownResponse(BaseModel):
    segments: List[SegmentBreakdownEntry]


class HeatmapEntry(BaseModel):
    day: str
    hour: int
    avg_open_rate: float
    campaign_count: int


class HeatmapPeak(BaseModel):
    day: Optional[str]
    hour: Optional[int]
    avg_open_rate: float


class HeatmapResponse(BaseModel):
    heatmap: List[HeatmapEntry]
    peak_time: HeatmapPeak


class TrendPoint(BaseModel):
    month: str
    Premium: float = 0
    Standard: float = 0
    Free: float = 0


class TrendsResponse(BaseModel):
    trends: List[TrendPoint]


class SubjectLine(BaseModel):
    subject: str
    predicted_open_rate: float
    character_count: int
    tone_match: str
    power_words: List[str]
    rank: int


class EmailBodyVariant(BaseModel):
    subject_complement: Optional[str] = None
    body: str
    cta: str
    word_count: int
    predicted_ctr: float

    @field_validator("predicted_ctr", mode="before")
    @classmethod
    def parse_ctr(cls, v) -> float:
        return float(str(v).rstrip("%").strip())


class EmailBodies(BaseModel):
    casual: EmailBodyVariant
    professional: EmailBodyVariant
    urgent: EmailBodyVariant


class AlternativeTime(BaseModel):
    hour: int
    hour_display: Optional[str] = None
    day: str
    confidence_pct: Optional[int] = None

    @field_validator("hour_display", mode="before")
    @classmethod
    def default_hour_display(cls, v, info) -> str:
        if v:
            return str(v)
        hour = (info.data or {}).get("hour", 0)
        suffix = "AM" if hour < 12 else "PM"
        display_hour = hour if hour <= 12 else hour - 12
        return f"{display_hour}:00 {suffix}"


class SendTimeRecommendation(BaseModel):
    best_hour: int
    best_hour_display: str
    best_day: str
    confidence_pct: int
    predicted_open_rate_lift: str
    reasoning: str
    alternative_times: List[AlternativeTime]
    timezone_note: str

    @field_validator("predicted_open_rate_lift", mode="before")
    @classmethod
    def coerce_lift_to_str(cls, v) -> str:
        return str(v)


class PredictedMetrics(BaseModel):
    predicted_open_rate: float
    predicted_ctr: float
    predicted_opens: int
    predicted_clicks: int
    baseline_open_rate: float
    baseline_ctr: float
    lift_open_rate: str
    lift_ctr: str
    segment_avg_open_rate: float


class OptimizationRequest(BaseModel):
    campaign_name: str = Field(min_length=3, max_length=120)
    target_segment: Segment
    campaign_type: CampaignType
    campaign_goal: str = Field(min_length=10, max_length=500)
    key_offer: str = Field(min_length=5, max_length=300)
    tone: Tone
    recipient_count: int = Field(ge=1, le=10_000_000)

    @field_validator("campaign_name", "campaign_goal", "key_offer")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()


class OptimizationResult(BaseModel):
    session_id: str
    campaign_name: str
    subject_lines: List[SubjectLine]
    email_bodies: EmailBodies
    send_time: SendTimeRecommendation
    predicted_metrics: PredictedMetrics
    created_at: datetime


class OptimizationHistoryEntry(BaseModel):
    session_id: str
    campaign_name: str
    target_segment: str
    campaign_type: str
    predicted_open_rate: float
    actual_open_rate: Optional[float]
    created_at: datetime


class OptimizationHistoryResponse(BaseModel):
    optimizations: List[OptimizationHistoryEntry]
    total: int


class UpdateActualsRequest(BaseModel):
    session_id: str = Field(min_length=5, max_length=120)
    actual_open_rate: float = Field(ge=0, le=100)
    actual_ctr: float = Field(ge=0, le=100)


class AccuracyStats(BaseModel):
    open_rate_predicted: float
    open_rate_actual: float
    open_rate_error_pct: float
    ctr_predicted: float
    ctr_actual: float
    ctr_error_pct: float


class UpdateActualsResponse(BaseModel):
    success: bool = True
    accuracy: AccuracyStats
