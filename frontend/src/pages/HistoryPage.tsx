import { FormEvent, useState } from "react";
import { Link } from "react-router-dom";
import toast from "react-hot-toast";
import EmptyState from "../components/shared/EmptyState";
import ErrorState from "../components/shared/ErrorState";
import LoadingSpinner from "../components/shared/LoadingSpinner";
import { useOptimizationHistory, useUpdateActuals } from "../hooks/useOptimize";
import { OptimizationHistoryEntry } from "../types";
import { formatDate, formatPercent } from "../utils/formatters";

const HistoryPage = () => {
  const { data, isLoading, error, refetch } = useOptimizationHistory();
  const updateActuals = useUpdateActuals();
  const [actuals, setActuals] = useState<Record<string, { actual_open_rate: string; actual_ctr: string }>>({});

  const handleSubmit = async (event: FormEvent<HTMLFormElement>, sessionId: string) => {
    event.preventDefault();
    const values = actuals[sessionId];
    if (!values?.actual_open_rate || !values.actual_ctr) {
      toast.error("Enter actual open rate and CTR");
      return;
    }
    try {
      const response = await updateActuals.mutateAsync({
        session_id: sessionId,
        actual_open_rate: Number(values.actual_open_rate),
        actual_ctr: Number(values.actual_ctr)
      });
      toast.success(`Prediction error ${response.accuracy.open_rate_error_pct}%`);
      refetch();
    } catch (submitError) {
      toast.error((submitError as Error).message);
    }
  };

  if (isLoading) {
    return <LoadingSpinner label="Loading optimization history..." />;
  }
  if (error) {
    return <ErrorState message={(error as Error).message} onRetry={() => refetch()} />;
  }
  if (!data || data.total === 0) {
    return <EmptyState description="No optimizations yet. Run your first campaign." title="No history yet" />;
  }

  return (
    <div className="space-y-6">
      <div>
        <p className="text-sm font-medium uppercase tracking-[0.2em] text-brand-primary">History</p>
        <h2 className="mt-2 text-3xl font-semibold text-brand-text">Review prior optimizations and measure prediction accuracy.</h2>
      </div>
      <div className="space-y-4">
        {data.optimizations.map((optimization: OptimizationHistoryEntry) => (
          <div className="card-surface p-6" key={optimization.session_id}>
            <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
              <div>
                <h3 className="text-xl font-semibold text-brand-text">{optimization.campaign_name}</h3>
                <p className="mt-2 text-sm text-brand-muted">
                  {optimization.target_segment} · {optimization.campaign_type} · Predicted open rate {formatPercent(optimization.predicted_open_rate)}
                </p>
                <p className="mt-1 text-sm text-brand-muted">Created {formatDate(optimization.created_at)}</p>
                <Link className="mt-4 inline-flex text-sm font-semibold text-brand-primary" to={`/results/${optimization.session_id}`}>
                  Reopen Results
                </Link>
              </div>
              <form className="grid gap-3 sm:grid-cols-3" onSubmit={(event) => handleSubmit(event, optimization.session_id)}>
                <input
                  className="input-base"
                  min={0}
                  placeholder="Actual open rate"
                  step="0.1"
                  type="number"
                  value={actuals[optimization.session_id]?.actual_open_rate || ""}
                  onChange={(event) =>
                    setActuals((current) => ({
                      ...current,
                      [optimization.session_id]: {
                        ...current[optimization.session_id],
                        actual_open_rate: event.target.value
                      }
                    }))
                  }
                />
                <input
                  className="input-base"
                  min={0}
                  placeholder="Actual CTR"
                  step="0.1"
                  type="number"
                  value={actuals[optimization.session_id]?.actual_ctr || ""}
                  onChange={(event) =>
                    setActuals((current) => ({
                      ...current,
                      [optimization.session_id]: {
                        ...current[optimization.session_id],
                        actual_ctr: event.target.value
                      }
                    }))
                  }
                />
                <button className="btn-primary" disabled={updateActuals.isPending} type="submit">
                  Save Actuals
                </button>
              </form>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default HistoryPage;
