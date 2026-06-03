import { HeatmapEntry } from "../../types";
import { formatHour } from "../../utils/formatters";

const DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"];
const HOURS = Array.from({ length: 10 }, (_, index) => index + 9);

const SendTimeHeatmap = ({ heatmap }: { heatmap: HeatmapEntry[] }) => {
  const values = heatmap.map((entry) => entry.avg_open_rate);
  const max = Math.max(...values, 1);
  const lookup = new Map(heatmap.map((entry) => [`${entry.day}-${entry.hour}`, entry]));

  return (
    <div className="card-surface p-6">
      <h3 className="text-lg font-semibold text-brand-text">Best Send Times</h3>
      <div className="mt-6 overflow-x-auto">
        <div className="grid min-w-[760px] grid-cols-[120px_repeat(10,minmax(60px,1fr))] gap-2">
          <div />
          {HOURS.map((hour) => (
            <div className="text-center text-xs font-semibold text-brand-muted" key={hour}>
              {formatHour(hour)}
            </div>
          ))}
          {DAYS.map((day) => (
            <div className="contents" key={day}>
              <div className="flex items-center text-sm font-medium text-brand-text" key={`${day}-label`}>
                {day.slice(0, 3)}
              </div>
              {HOURS.map((hour) => {
                const entry = lookup.get(`${day}-${hour}`);
                const intensity = entry ? Math.max(0.15, entry.avg_open_rate / max) : 0.06;
                return (
                  <div
                    className="flex h-16 items-center justify-center rounded-2xl text-xs font-semibold text-brand-text"
                    key={`${day}-${hour}`}
                    style={{ backgroundColor: `rgba(99, 102, 241, ${intensity})` }}
                    title={entry ? `${entry.avg_open_rate}% open rate across ${entry.campaign_count} campaigns` : "No data"}
                  >
                    {entry ? `${entry.avg_open_rate}%` : "-"}
                  </div>
                );
              })}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default SendTimeHeatmap;
