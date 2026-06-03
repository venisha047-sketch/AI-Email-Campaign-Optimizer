import { SendTimeRecommendation } from "../../types";

const SendTimeResults = ({ recommendation }: { recommendation: SendTimeRecommendation }) => (
  <div className="card-surface p-6">
    <h3 className="text-2xl font-semibold text-brand-text">
      Best Send Time: {recommendation.best_day} at {recommendation.best_hour_display} EST
    </h3>
    <p className="mt-4 text-sm text-brand-muted">
      Confidence: {recommendation.confidence_pct}% · Predicted open-rate lift: {recommendation.predicted_open_rate_lift}
    </p>
    <p className="mt-4 text-base leading-7 text-brand-text">{recommendation.reasoning}</p>
    <div className="mt-6 grid gap-4 sm:grid-cols-2">
      {recommendation.alternative_times.map((time) => (
        <div className="rounded-2xl border border-brand-border bg-slate-50 p-4" key={`${time.day}-${time.hour}`}>
          <p className="font-semibold text-brand-text">
            {time.day} · {time.hour_display}
          </p>
          <p className="mt-1 text-sm text-brand-muted">{time.confidence_pct}% confidence</p>
        </div>
      ))}
    </div>
    <p className="mt-6 text-sm text-brand-muted">{recommendation.timezone_note}</p>
  </div>
);

export default SendTimeResults;

