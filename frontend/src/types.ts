export interface Run {
  id: number;
  name: string;
  trim_enabled: 0 | 1 | boolean;
  created_at: string;
  turn_count: number;
  tokens_saved: number;
  avg_grounding_score: number;
  total_cost_usd: number;
}

export interface Turn {
  id: number;
  run_id: number;
  turn_number: number;
  tokens_before: number;
  tokens_after: number;
  grounding_score: number;
  cost_usd: number;
  timestamp: string;
}

export interface CompareResult {
  run_a: number;
  run_b: number;
  tokens_saved: number;
  cost_saved: number;
  grounding_diff: number;
  a: {
    turns: Turn[];
    total_tokens: number;
    total_cost: number;
    avg_grounding: number;
  };
  b: {
    turns: Turn[];
    total_tokens: number;
    total_cost: number;
    avg_grounding: number;
  };
}
