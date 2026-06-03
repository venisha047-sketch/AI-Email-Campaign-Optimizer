import { PredictedMetrics } from "../../types";
import { formatCompactNumber, formatPercent } from "../../utils/formatters";

const CampaignScore = ({ metrics }: { metrics: PredictedMetrics }) => (
  <div className="card-surface bg-gradient-to-r from-indigo-600 to-violet-500 p-6 text-white">
    <p className="text-sm font-medium uppercase tracking-[0.2em] text-indigo-100">Campaign Performance Prediction</p>
    <div className="mt-5 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      <div>
        <p className="text-indigo-100">Predicted Open Rate</p>
        <p className="mt-2 text-3xl font-semibold">{formatPercent(metrics.predicted_open_rate)}</p>
        <p className="text-sm text-indigo-100">vs baseline {formatPercent(metrics.baseline_open_rate)}</p>
      </div>
      <div>
        <p className="text-indigo-100">Predicted CTR</p>
        <p className="mt-2 text-3xl font-semibold">{formatPercent(metrics.predicted_ctr)}</p>
        <p className="text-sm text-indigo-100">vs baseline {formatPercent(metrics.baseline_ctr)}</p>
      </div>
      <div>
        <p className="text-indigo-100">Predicted Opens</p>
        <p className="mt-2 text-3xl font-semibold">{formatCompactNumber(metrics.predicted_opens)}</p>
      </div>
      <div>
        <p className="text-indigo-100">Predicted Clicks</p>
        <p className="mt-2 text-3xl font-semibold">{formatCompactNumber(metrics.predicted_clicks)}</p>
      </div>
    </div>
  </div>
);

export default CampaignScore;

