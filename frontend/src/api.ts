import type { CompareResult, Run, Turn } from "./types";

async function fetchJson<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Request failed: ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export function getRuns(): Promise<Run[]> {
  return fetchJson<Run[]>("/api/runs");
}

export function getTurns(runId: number): Promise<Turn[]> {
  return fetchJson<Turn[]>(`/api/runs/${runId}/turns`);
}

export function compareRuns(a: number, b: number): Promise<CompareResult> {
  return fetchJson<CompareResult>(`/api/compare/${a}/${b}`);
}

export function createRun(name: string, trimEnabled: boolean): Promise<{ run_id: number }> {
  return fetchJson<{ run_id: number }>("/api/runs", {
    method: "POST",
    body: JSON.stringify({ name, trim_enabled: trimEnabled })
  });
}
