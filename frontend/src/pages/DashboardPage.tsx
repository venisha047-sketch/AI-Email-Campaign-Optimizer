import { useMemo, useState } from "react";
import { useAnalytics } from "../hooks/useAnalytics";
import { useCampaigns } from "../hooks/useCampaigns";
import CampaignTable from "../components/dashboard/CampaignTable";
import OpenRateChart from "../components/dashboard/OpenRateChart";
import SegmentChart from "../components/dashboard/SegmentChart";
import SendTimeHeatmap from "../components/dashboard/SendTimeHeatmap";
import StatsCards from "../components/dashboard/StatsCards";
import EmptyState from "../components/shared/EmptyState";
import ErrorState from "../components/shared/ErrorState";
import LoadingSpinner from "../components/shared/LoadingSpinner";

const DashboardPage = () => {
  const [search, setSearch] = useState("");
  const [summaryQuery, segmentQuery, heatmapQuery, trendsQuery] = useAnalytics();
  const campaignsQuery = useCampaigns({ limit: 50, offset: 0, sort_by: "open_rate", sort_dir: "desc", search });

  const isLoading = [summaryQuery, segmentQuery, heatmapQuery, trendsQuery, campaignsQuery].some((query) => query.isLoading);
  const errorMessage = [summaryQuery, segmentQuery, heatmapQuery, trendsQuery, campaignsQuery]
    .map((query) => query.error)
    .find(Boolean) as Error | undefined;

  const hasData = useMemo(() => (summaryQuery.data?.total_campaigns || 0) > 0, [summaryQuery.data]);

  if (isLoading) {
    return <LoadingSpinner label="Loading dashboard..." />;
  }

  if (errorMessage) {
    return <ErrorState message={errorMessage.message} onRetry={() => window.location.reload()} />;
  }

  if (!hasData || !summaryQuery.data || !segmentQuery.data || !heatmapQuery.data || !trendsQuery.data || !campaignsQuery.data) {
    return <EmptyState description="No campaigns yet. Upload your first CSV." title="No campaign data available" />;
  }

  return (
    <div className="space-y-6">
      <StatsCards summary={summaryQuery.data} />
      <div className="grid gap-6 xl:grid-cols-2">
        <OpenRateChart trends={trendsQuery.data.trends} />
        <SegmentChart segments={segmentQuery.data.segments} />
      </div>
      <SendTimeHeatmap heatmap={heatmapQuery.data.heatmap} />
      <CampaignTable campaigns={campaignsQuery.data.campaigns} onSearchChange={setSearch} total={campaignsQuery.data.total} />
    </div>
  );
};

export default DashboardPage;

