import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";
import type { Turn } from "../types";

interface TokenChartProps {
  turns: Turn[];
  title?: string;
}

export default function TokenChart({ turns, title = "Tokens by turn" }: TokenChartProps) {
  return (
    <div className="rounded-lg border border-line bg-panel p-4">
      <div className="mb-4 flex items-center justify-between">
        <h2 className="text-base font-semibold text-white">{title}</h2>
        <span className="text-sm text-slate-500">{turns.length} turns</span>
      </div>
      <div className="h-72">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={turns} margin={{ top: 8, right: 16, bottom: 8, left: 0 }}>
            <CartesianGrid stroke="#2a2f3d" strokeDasharray="3 3" />
            <XAxis dataKey="turn_number" stroke="#94a3b8" />
            <YAxis stroke="#94a3b8" width={58} />
            <Tooltip
              contentStyle={{
                background: "#171a23",
                border: "1px solid #2a2f3d",
                borderRadius: 8,
                color: "#f8fafc"
              }}
            />
            <Line
              type="monotone"
              dataKey="tokens_before"
              name="Tokens"
              stroke="#7c3aed"
              strokeWidth={3}
              dot={{ fill: "#7c3aed", r: 4 }}
              activeDot={{ r: 6 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
