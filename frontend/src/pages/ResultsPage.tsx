import { useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";
import CampaignScore from "../components/optimize/CampaignScore";
import EmailBodyResults from "../components/optimize/EmailBodyResults";
import SendTimeResults from "../components/optimize/SendTimeResults";
import SubjectLineResults from "../components/optimize/SubjectLineResults";
import ErrorState from "../components/shared/ErrorState";
import LoadingSpinner from "../components/shared/LoadingSpinner";
import { useOptimization } from "../hooks/useOptimize";

const tabs = [
  { id: "subjects", label: "Subject Lines" },
  { id: "bodies", label: "Email Body" },
  { id: "send-time", label: "Send Time" }
] as const;

const ResultsPage = () => {
  const { sessionId = "" } = useParams();
  const { data, isLoading, error, refetch } = useOptimization(sessionId);
  const [activeTab, setActiveTab] = useState<(typeof tabs)[number]["id"]>("subjects");
  const topSubject = useMemo(() => data?.subject_lines?.[0]?.subject || "", [data]);

  if (isLoading) {
    return <LoadingSpinner label="Loading optimization results..." />;
  }
  if (error || !data) {
    return <ErrorState message={(error as Error)?.message || "Optimization not found."} onRetry={() => refetch()} />;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <Link className="text-sm font-medium text-brand-primary" to="/dashboard">
            Back to Dashboard
          </Link>
          <h2 className="mt-2 text-3xl font-semibold text-brand-text">Results: {data.campaign_name}</h2>
        </div>
      </div>
      <CampaignScore metrics={data.predicted_metrics} />
      <div className="flex flex-wrap gap-3">
        {tabs.map((tab) => (
          <button
            className={`rounded-xl px-4 py-3 text-sm font-semibold ${
              tab.id === activeTab ? "bg-brand-primary text-white" : "bg-white text-brand-text"
            }`}
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            type="button"
          >
            {tab.label}
          </button>
        ))}
      </div>
      {activeTab === "subjects" ? <SubjectLineResults subjectLines={data.subject_lines} /> : null}
      {activeTab === "bodies" ? <EmailBodyResults emailBodies={data.email_bodies} suggestedSubject={topSubject} /> : null}
      {activeTab === "send-time" ? <SendTimeResults recommendation={data.send_time} /> : null}
    </div>
  );
};

export default ResultsPage;

