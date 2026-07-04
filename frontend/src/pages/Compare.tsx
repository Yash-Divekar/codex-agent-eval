import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { compareRuns } from "../api";
import MetricCard from "../components/MetricCard";
import TokenChart from "../components/TokenChart";
import type { CompareResult } from "../types";

export default function Compare() {
  const params = useParams();
  const [result, setResult] = useState<CompareResult | null>(null);
  const [error, setError] = useState<string>("");

  useEffect(() => {
    const a = Number(params.a);
    const b = Number(params.b);
    if (!a || !b) {
      setError("Invalid run ids");
      return;
    }
    compareRuns(a, b)
      .then(setResult)
      .catch((err: Error) => setError(err.message));
  }, [params.a, params.b]);

  if (error) {
    return (
      <div className="space-y-4">
        <Link to="/" className="text-sm text-accent">
          Back to dashboard
        </Link>
        <div className="rounded-lg border border-red-500/40 bg-red-500/10 p-4 text-sm text-red-200">
          {error}
        </div>
      </div>
    );
  }

  if (!result) {
    return <div className="text-slate-400">Loading comparison...</div>;
  }

  return (
    <div className="space-y-6">
      <Link to="/" className="text-sm text-accent">
        Back to dashboard
      </Link>

      <section className="grid gap-4 lg:grid-cols-2">
        <TokenChart turns={result.a.turns} title={`Run ${result.run_a}`} />
        <TokenChart turns={result.b.turns} title={`Run ${result.run_b}`} />
      </section>

      <section className="grid gap-4 md:grid-cols-3">
        <MetricCard label="Tokens Saved" value={result.tokens_saved.toLocaleString()} />
        <MetricCard label="Cost Saved" value={`$${result.cost_saved.toFixed(6)}`} />
        <MetricCard label="Grounding Score Δ" value={`${(result.grounding_diff * 100).toFixed(1)}%`} />
      </section>
    </div>
  );
}
