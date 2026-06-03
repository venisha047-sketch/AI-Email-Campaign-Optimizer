import axios from "axios";
import {
  AccuracyResponse,
  CampaignListResponse,
  DashboardSummary,
  HeatmapEntry,
  OptimizationHistoryEntry,
  OptimizationResult,
  OptimizeFormData,
  SegmentBreakdownEntry,
  TrendPoint,
  UpdateActualsPayload,
  UploadResponse
} from "../types";

const api = axios.create({
  baseURL: process.env.REACT_APP_API_BASE_URL || "http://localhost:8000"
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const detail = error.response?.data?.detail;
    const message =
      typeof detail === "string"
        ? detail
        : detail?.detail || detail?.error || "Request failed. Please try again.";
    return Promise.reject(new Error(message));
  }
);

export const uploadCampaignCSV = async (file: File): Promise<UploadResponse> => {
  const formData = new FormData();
  formData.append("file", file);
  const { data } = await api.post<UploadResponse>("/api/campaigns/upload", formData, {
    headers: { "Content-Type": "multipart/form-data" }
  });
  return data;
};

export const loadSampleData = async (): Promise<UploadResponse> => {
  const { data } = await api.post<UploadResponse>("/api/campaigns/load-sample");
  return data;
};

export const getCampaigns = async (params: Record<string, string | number | undefined>): Promise<CampaignListResponse> => {
  const { data } = await api.get<CampaignListResponse>("/api/campaigns", { params });
  return data;
};

export const getSummary = async (): Promise<DashboardSummary> => {
  const { data } = await api.get<DashboardSummary>("/api/analytics/summary");
  return data;
};

export const getSegmentBreakdown = async (): Promise<{ segments: SegmentBreakdownEntry[] }> => {
  const { data } = await api.get<{ segments: SegmentBreakdownEntry[] }>("/api/analytics/segment-breakdown");
  return data;
};

export const getSendTimeHeatmap = async (segment?: string): Promise<{ heatmap: HeatmapEntry[]; peak_time: { day: string | null; hour: number | null; avg_open_rate: number } }> => {
  const { data } = await api.get("/api/analytics/send-time-heatmap", { params: segment ? { segment } : {} });
  return data;
};

export const getTrends = async (): Promise<{ trends: TrendPoint[] }> => {
  const { data } = await api.get<{ trends: TrendPoint[] }>("/api/analytics/trends");
  return data;
};

export const generateOptimization = async (payload: OptimizeFormData): Promise<OptimizationResult> => {
  const { data } = await api.post<OptimizationResult>("/api/optimize/generate", payload);
  return data;
};

export const getOptimization = async (sessionId: string): Promise<OptimizationResult> => {
  const { data } = await api.get<OptimizationResult>(`/api/optimize/${sessionId}`);
  return data;
};

export const getOptimizationHistory = async (): Promise<{ optimizations: OptimizationHistoryEntry[]; total: number }> => {
  const { data } = await api.get<{ optimizations: OptimizationHistoryEntry[]; total: number }>("/api/optimize/history");
  return data;
};

export const updateActuals = async (payload: UpdateActualsPayload): Promise<AccuracyResponse> => {
  const { data } = await api.post<AccuracyResponse>("/api/optimize/update-actuals", payload);
  return data;
};

export default api;

