import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { TrendPoint } from "../../types";

const OpenRateChart = ({ trends }: { trends: TrendPoint[] }) => (
  <div className="card-surface p-6">
    <h3 className="text-lg font-semibold text-brand-text">Open Rate Over Time</h3>
    <div className="mt-6 h-80">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={trends}>
          <CartesianGrid stroke="#E5E7EB" strokeDasharray="3 3" />
          <XAxis dataKey="month" />
          <YAxis unit="%" />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="Premium" stroke="#6366F1" strokeWidth={3} />
          <Line type="monotone" dataKey="Standard" stroke="#6B7280" strokeWidth={2} />
          <Line type="monotone" dataKey="Free" stroke="#8B5CF6" strokeWidth={2} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  </div>
);

export default OpenRateChart;

