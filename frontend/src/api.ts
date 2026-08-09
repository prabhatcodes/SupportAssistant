import type { QueryResponse, Summary, Trace } from "./types";

export async function sendQuery(query: string, sessionId: string): Promise<QueryResponse> {
  const res = await fetch("/query", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, session_id: sessionId }),
  });
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(`query failed (${res.status}): ${detail}`);
  }
  return res.json();
}

export async function fetchSummary(): Promise<Summary> {
  const res = await fetch("/telemetry/summary");
  if (!res.ok) throw new Error("summary fetch failed");
  return res.json();
}

export async function fetchRecent(limit = 20): Promise<Trace[]> {
  const res = await fetch(`/telemetry/recent?limit=${limit}`);
  if (!res.ok) throw new Error("recent fetch failed");
  return res.json();
}
