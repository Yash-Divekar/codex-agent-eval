import { useEffect, useMemo, useState } from "react";
import { getRuns, getTurns } from "../api";
import MetricCard from "../components/MetricCard";
import RunTable from "../components/RunTable";
import TokenChart from "../components/TokenChart";
import type { Run, Turn } from "../types";

export default function Dashboard() {
  const [runs, setRuns] = useState<Run[]>([]);
  const [turns, setTurns] = useState<Turn[]>([]);
  const [error, setError] = useState<string>("");

  useEffect(() => {
    getRuns()
      .then(async (loadedRuns) => {
        setRuns(loadedRuns);
        if (loadedRuns[0]) {
          setTurns(await getTurns(loadedRuns[0].id));
        }
      })
      .catch((err: Error) => setError(err.message));
  }, []);

  const metrics = useMemo(() => {
    const totalTokensSaved = runs.reduce((sum, run) => sum + Number(run.tokens_saved || 0), 0);
    const weightedGrounding = runs.reduce(
      (sum, run) => sum + Number(run.avg_grounding_score || 0) * Number(run.turn_count || 0),
      0
    );
    const totalTurns = runs.reduce((sum, run) => sum + Number(run.turn_count || 0), 0);
    return {
      totalRuns: runs.length,
      totalTokensSaved,
      avgGrounding: totalTurns ? weightedGrounding / totalTurns : 0
    };
  }, [runs]);

  return (
    <div className="space-y-6">
      <section className="grid gap-4 md:grid-cols-3">
        <MetricCard label="Total Runs" value={metrics.totalRuns} />
        <MetricCard label="Total Tokens Saved" value={metrics.totalTokensSaved.toLocaleString()} />
        <MetricCard label="Avg Grounding Score" value={`${(metrics.avgGrounding * 100).toFixed(1)}%`} />
      </section>

      {error ? (
        <div className="rounded-lg border border-red-500/40 bg-red-500/10 p-4 text-sm text-red-200">
          {error}
        </div>
      ) : null}

      <TokenChart turns={turns} title={runs[0] ? `Latest run: ${runs[0].name}` : "Latest run"} />
      <RunTable runs={runs} />
    </div>
  );
}
