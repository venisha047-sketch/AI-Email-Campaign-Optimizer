import { Trophy } from "lucide-react";
import { SubjectLine } from "../../types";
import { formatPercent } from "../../utils/formatters";
import CopyButton from "../shared/CopyButton";

const SubjectLineResults = ({ subjectLines }: { subjectLines: SubjectLine[] }) => (
  <div className="space-y-4">
    {subjectLines.map((subjectLine) => (
      <div className="card-surface p-5" key={subjectLine.rank}>
        <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <p className="inline-flex items-center gap-2 text-sm font-semibold text-brand-primary">
              <Trophy size={16} />
              Rank {subjectLine.rank} · Predicted Open Rate {formatPercent(subjectLine.predicted_open_rate)}
            </p>
            <h3 className="mt-3 text-xl font-semibold text-brand-text">{subjectLine.subject}</h3>
            <p className="mt-2 text-sm text-brand-muted">
              {subjectLine.character_count} characters · Tone match: {subjectLine.tone_match}
            </p>
            <p className="mt-1 text-sm text-brand-muted">Power words: {subjectLine.power_words.join(", ") || "None"}</p>
          </div>
          <CopyButton label="Copy" value={subjectLine.subject} />
        </div>
      </div>
    ))}
  </div>
);

export default SubjectLineResults;

