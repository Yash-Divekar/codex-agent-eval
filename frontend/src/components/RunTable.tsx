import { Link } from "react-router-dom";
import type { Run } from "../types";

interface RunTableProps {
  runs: Run[];
}

export default function RunTable({ runs }: RunTableProps) {
  const latestBaseline = runs.find((run) => !Boolean(run.trim_enabled));

  return (
    <div className="overflow-hidden rounded-lg border border-line bg-panel">
      <table className="w-full border-collapse text-left text-sm">
        <thead className="bg-white/5 text-slate-400">
          <tr>
            <th className="px-4 py-3 font-medium">Name</th>
            <th className="px-4 py-3 font-medium">Trim</th>
            <th className="px-4 py-3 font-medium">Turns</th>
            <th className="px-4 py-3 font-medium">Avg grounding</th>
            <th className="px-4 py-3 font-medium">Compare</th>
          </tr>
        </thead>
        <tbody>
          {runs.map((run) => {
            const compareTarget = latestBaseline && latestBaseline.id !== run.id ? latestBaseline.id : runs.find((candidate) => candidate.id !== run.id)?.id;
            return (
              <tr key={run.id} className="border-t border-line">
                <td className="px-4 py-3 text-white">{run.name}</td>
                <td className="px-4 py-3">
                  <span className={Boolean(run.trim_enabled) ? "text-emerald-300" : "text-slate-400"}>
                    {Boolean(run.trim_enabled) ? "On" : "Off"}
                  </span>
                </td>
                <td className="px-4 py-3 text-slate-300">{run.turn_count}</td>
                <td className="px-4 py-3 text-slate-300">
                  {(run.avg_grounding_score * 100).toFixed(1)}%
                </td>
                <td className="px-4 py-3">
                  {compareTarget ? (
                    <Link
                      to={`/compare/${compareTarget}/${run.id}`}
                      className="rounded bg-accent px-3 py-1.5 text-xs font-semibold text-white"
                    >
                      Compare
                    </Link>
                  ) : (
                    <span className="text-slate-600">Need 2 runs</span>
                  )}
                </td>
              </tr>
            );
          })}
          {runs.length === 0 ? (
            <tr>
              <td className="px-4 py-8 text-center text-slate-500" colSpan={5}>
                No runs recorded yet.
              </td>
            </tr>
          ) : null}
        </tbody>
      </table>
    </div>
  );
}
