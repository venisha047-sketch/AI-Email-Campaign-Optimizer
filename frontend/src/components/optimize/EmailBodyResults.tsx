import { useState } from "react";
import { EmailBodies } from "../../types";
import { formatPercent } from "../../utils/formatters";
import CopyButton from "../shared/CopyButton";

const variantLabels = {
  casual: "Casual",
  professional: "Professional",
  urgent: "Urgent"
} as const;

const EmailBodyResults = ({ emailBodies, suggestedSubject }: { emailBodies: EmailBodies; suggestedSubject: string }) => {
  const keys = Object.keys(emailBodies) as Array<keyof EmailBodies>;
  const [active, setActive] = useState<keyof EmailBodies>("urgent");
  const variant = emailBodies[active];

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap gap-3">
        {keys.map((key) => (
          <button
            className={`rounded-xl px-4 py-3 text-sm font-semibold transition ${
              key === active ? "bg-brand-primary text-white" : "bg-white text-brand-text"
            }`}
            key={key}
            onClick={() => setActive(key)}
            type="button"
          >
            {variantLabels[key]} · {formatPercent(emailBodies[key].predicted_ctr)}
          </button>
        ))}
      </div>
      <div className="card-surface p-6">
        <p className="text-sm text-brand-muted">Subject</p>
        <h3 className="mt-2 text-lg font-semibold text-brand-text">{suggestedSubject}</h3>
        <div className="mt-6 rounded-2xl border border-brand-border bg-slate-50 p-6">
          <pre className="whitespace-pre-wrap text-sm leading-7 text-brand-text">{variant.body}</pre>
        </div>
        <div className="mt-5 flex flex-wrap gap-3">
          <CopyButton label="Copy Email" value={variant.body} />
          <CopyButton label="Copy CTA" value={variant.cta} />
        </div>
      </div>
    </div>
  );
};

export default EmailBodyResults;
