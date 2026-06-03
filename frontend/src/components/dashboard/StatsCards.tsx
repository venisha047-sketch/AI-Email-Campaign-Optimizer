import { Activity, ArrowUpRight, Mail, MousePointerClick, Send, Trophy } from "lucide-react";
import { DashboardSummary } from "../../types";
import { formatCompactNumber, formatPercent } from "../../utils/formatters";

const cards = (summary: DashboardSummary) => [
  { title: "Campaigns", value: summary.total_campaigns.toString(), sub: `${summary.trend.direction} ${summary.trend.change_pct}%`, icon: Mail },
  { title: "Avg Open Rate", value: formatPercent(summary.avg_open_rate), sub: `vs baseline ${formatPercent(summary.best_segment.avg_open_rate)}`, icon: Activity },
  { title: "Avg CTR", value: formatPercent(summary.avg_ctr), sub: `Conversion ${formatPercent(summary.avg_conversion_rate)}`, icon: MousePointerClick },
  { title: "Best Segment", value: summary.best_segment.name, sub: `${formatPercent(summary.best_segment.avg_open_rate)} open rate`, icon: Trophy },
  { title: "Total Sent", value: formatCompactNumber(summary.total_emails_sent), sub: `${summary.best_send_time.day || "N/A"} ${summary.best_send_time.hour_display}`, icon: Send }
];

const StatsCards = ({ summary }: { summary: DashboardSummary }) => (
  <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-5">
    {cards(summary).map(({ title, value, sub, icon: Icon }) => (
      <div className="card-surface p-5" key={title}>
        <div className="flex items-start justify-between">
          <div>
            <p className="text-sm font-medium text-brand-muted">{title}</p>
            <p className="mt-3 text-2xl font-semibold text-brand-text">{value}</p>
          </div>
          <div className="rounded-2xl bg-indigo-50 p-3 text-brand-primary">
            <Icon size={20} />
          </div>
        </div>
        <p className="mt-4 inline-flex items-center gap-1 text-sm text-brand-muted">
          <ArrowUpRight size={14} className="text-brand-success" />
          {sub}
        </p>
      </div>
    ))}
  </div>
);

export default StatsCards;

