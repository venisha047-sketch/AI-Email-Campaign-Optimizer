import { useQueries } from "@tanstack/react-query";
import { getSegmentBreakdown, getSendTimeHeatmap, getSummary, getTrends } from "../api/client";

export const useAnalytics = () =>
  useQueries({
    queries: [
      { queryKey: ["summary"], queryFn: getSummary },
      { queryKey: ["segment-breakdown"], queryFn: getSegmentBreakdown },
      { queryKey: ["heatmap"], queryFn: () => getSendTimeHeatmap() },
      { queryKey: ["trends"], queryFn: getTrends }
    ]
  });

