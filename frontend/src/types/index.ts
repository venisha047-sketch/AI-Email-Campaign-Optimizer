export interface Campaign {
  id: number;
  campaign_name: string;
  sent_date: string;
  subject_line: string;
  recipient_count: number;
  open_count: number;
  click_count: number;
  conversion_count: number;
  open_rate: number;
  click_through_rate: number;
  conversion_rate: number;
  send_hour: number;
  send_day_of_week: string;
  audience_segment: string;
  campaign_type: string;
  created_at: string;
}

export interface SubjectLine {
  subject: string;
  predicted_open_rate: number;
  character_count: number;
  tone_match: string;
  power_words: string[];
  rank: number;
}

export interface EmailBody {
  subject_complement?: string;
  body: string;
  cta: string;
  word_count: number;
  predicted_ctr: number;
}

export interface EmailBodies {
  casual: EmailBody;
  professional: EmailBody;
  urgent: EmailBody;
}

export interface AlternativeTime {
  hour: number;
  hour_display: string;
  day: string;
  confidence_pct: number;
}

export interface SendTimeRecommendation {
  best_hour: number;
  best_hour_display: string;
  best_day: string;
  confidence_pct: number;
  predicted_open_rate_lift: string;
  reasoning: string;
  alternative_times: AlternativeTime[];
  timezone_note: string;
}

export interface PredictedMetrics {
  predicted_open_rate: number;
  predicted_ctr: number;
  predicted_opens: number;
  predicted_clicks: number;
  baseline_open_rate: number;
  baseline_ctr: number;
  lift_open_rate: string;
  lift_ctr: string;
  segment_avg_open_rate: number;
}

export interface OptimizationResult {
  session_id: string;
  campaign_name: string;
  subject_lines: SubjectLine[];
  email_bodies: EmailBodies;
  send_time: SendTimeRecommendation;
  predicted_metrics: PredictedMetrics;
  created_at: string;
}

export interface OptimizeFormData {
  campaign_name: string;
  target_segment: Segment;
  campaign_type: CampaignType;
  campaign_goal: string;
  key_offer: string;
  tone: Tone;
  recipient_count: number;
}

export interface DashboardSummary {
  total_campaigns: number;
  total_emails_sent: number;
  avg_open_rate: number;
  avg_ctr: number;
  avg_conversion_rate: number;
  best_segment: { name: string; avg_open_rate: number };
  best_performing_campaign: { name: string; open_rate: number };
  best_send_time: { hour: number | null; hour_display: string; day: string | null };
  trend: { direction: string; change_pct: number; period: string };
}

export interface SegmentBreakdownEntry {
  segment: string;
  campaign_count: number;
  avg_open_rate: number;
  avg_ctr: number;
  best_send_hour: number | null;
  best_send_day: string | null;
  top_subject_keywords: string[];
}

export interface HeatmapEntry {
  day: string;
  hour: number;
  avg_open_rate: number;
  campaign_count: number;
}

export interface TrendPoint {
  month: string;
  Premium: number;
  Standard: number;
  Free: number;
}

export interface UploadResponse {
  success: boolean;
  campaigns_added: number;
  date_range: { from: string | null; to: string | null };
  segments_found: string[];
  duplicates_skipped: number;
  errors: string[];
}

export interface CampaignListResponse {
  campaigns: Campaign[];
  total: number;
  page: number;
  per_page: number;
}

export interface OptimizationHistoryEntry {
  session_id: string;
  campaign_name: string;
  target_segment: string;
  campaign_type: string;
  predicted_open_rate: number;
  actual_open_rate: number | null;
  created_at: string;
}

export interface UpdateActualsPayload {
  session_id: string;
  actual_open_rate: number;
  actual_ctr: number;
}

export interface AccuracyResponse {
  success: boolean;
  accuracy: {
    open_rate_predicted: number;
    open_rate_actual: number;
    open_rate_error_pct: number;
    ctr_predicted: number;
    ctr_actual: number;
    ctr_error_pct: number;
  };
}

export type Segment = "Premium" | "Standard" | "Free" | "All Segments";
export type CampaignType = "Promotional" | "Newsletter" | "Product Update" | "Re-engagement" | "Sales";
export type Tone = "Casual" | "Professional" | "Urgent" | "Storytelling";

