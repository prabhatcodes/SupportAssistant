export interface QueryResponse {
  answer: string;
  sources: string[];
  escalated: boolean;
  trace_id: string;
  tier: string | null;
  routing_reason: string | null;
}

export interface TraceStep {
  agent: string;
  tool: string | null;
  model: string | null;
  tier: string | null;
  tokens_in: number;
  tokens_out: number;
  latency_ms: number;
}

export interface Trace {
  trace_id: string;
  started_at: string;
  steps: TraceStep[];
  tokens_in: number;
  tokens_out: number;
  latency_ms: number;
  retries: number;
  routing_reason: string | null;
  model_used: string | null;
  tier?: string | null;
}

export interface TierStats {
  calls: number;
  tokens_in: number;
  tokens_out: number;
}

export interface Summary {
  total_queries: number;
  flash: TierStats;
  pro: TierStats;
  avg_compose_latency_ms: number | null;
  retried_calls: number;
  escalations: number;
  estimated_cost_usd: number;
  all_pro_baseline_usd: number;
  cost_saved_usd: number;
}

export interface ChatMessage {
  role: "user" | "assistant";
  text: string;
  sources?: string[];
  escalated?: boolean;
  traceId?: string;
  tier?: string | null;
}
