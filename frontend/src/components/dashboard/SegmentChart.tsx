import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { SegmentBreakdownEntry } from "../../types";

const SegmentChart = ({ segments }: { segments: SegmentBreakdownEntry[] }) => (
  <div className="card-surface p-6">
    <h3 className="text-lg font-semibold text-brand-text">Performance by Segment</h3>
    <div className="mt-6 h-80">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={segments}>
          <CartesianGrid stroke="#E5E7EB" strokeDasharray="3 3" />
          <XAxis dataKey="segment" />
          <YAxis unit="%" />
          <Tooltip />
          <Bar dataKey="avg_open_rate" fill="#6366F1" radius={[8, 8, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  </div>
);

export default SegmentChart;

