import { useState } from "react";
import { Search } from "lucide-react";
import { Campaign } from "../../types";
import { formatCompactNumber, formatDate, formatPercent } from "../../utils/formatters";

const CampaignTable = ({
  campaigns,
  total,
  onSearchChange
}: {
  campaigns: Campaign[];
  total: number;
  onSearchChange: (value: string) => void;
}) => {
  const [search, setSearch] = useState("");

  return (
    <div className="card-surface overflow-hidden">
      <div className="flex flex-col gap-4 border-b border-brand-border p-6 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h3 className="text-lg font-semibold text-brand-text">Recent Campaigns</h3>
          <p className="text-sm text-brand-muted">{total} campaigns loaded</p>
        </div>
        <label className="relative block w-full sm:w-80">
          <Search className="absolute left-4 top-1/2 -translate-y-1/2 text-brand-muted" size={16} />
          <input
            className="input-base pl-11"
            onChange={(event) => {
              setSearch(event.target.value);
              onSearchChange(event.target.value);
            }}
            placeholder="Search campaigns"
            value={search}
          />
        </label>
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-brand-border">
          <thead className="bg-slate-50 text-left text-xs uppercase tracking-wide text-brand-muted">
            <tr>
              <th className="px-6 py-4">Campaign</th>
              <th className="px-6 py-4">Date</th>
              <th className="px-6 py-4">Open Rate</th>
              <th className="px-6 py-4">CTR</th>
              <th className="px-6 py-4">Segment</th>
              <th className="px-6 py-4">Sent</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-brand-border bg-white">
            {campaigns.map((campaign) => (
              <tr className="hover:bg-slate-50" key={campaign.id}>
                <td className="px-6 py-4">
                  <p className="font-medium text-brand-text">{campaign.campaign_name}</p>
                  <p className="text-sm text-brand-muted">{campaign.subject_line}</p>
                </td>
                <td className="px-6 py-4 text-sm text-brand-muted">{formatDate(campaign.sent_date)}</td>
                <td className="px-6 py-4 font-semibold text-brand-text">{formatPercent(campaign.open_rate)}</td>
                <td className="px-6 py-4 text-sm text-brand-muted">{formatPercent(campaign.click_through_rate)}</td>
                <td className="px-6 py-4 text-sm text-brand-text">{campaign.audience_segment}</td>
                <td className="px-6 py-4 text-sm text-brand-muted">{formatCompactNumber(campaign.recipient_count)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default CampaignTable;

