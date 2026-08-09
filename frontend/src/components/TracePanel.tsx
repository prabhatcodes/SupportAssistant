import type { Trace } from "../types";

function StepRow({ trace }: { trace: Trace }) {
  return (
    <div className="space-y-1">
      {trace.steps.map((s, i) => (
        <div key={i} className="flex items-center gap-2 text-xs">
          <span className="w-40 shrink-0 truncate font-mono text-slate-300">
            {s.agent}
            {s.tool ? ` › ${s.tool}` : ""}
          </span>
          {s.tier && (
            <span
              className={
                s.tier === "pro"
                  ? "rounded bg-amber-500/20 px-1 text-[10px] text-amber-300"
                  : "rounded bg-emerald-500/20 px-1 text-[10px] text-emerald-300"
              }
              title={s.model ?? undefined}
            >
              {s.tier}
            </span>
          )}
          {s.tokens_in + s.tokens_out > 0 && (
            <span className="text-slate-500">
              {s.tokens_in}→{s.tokens_out} tok
            </span>
          )}
          {s.latency_ms > 0 && <span className="text-slate-500">{s.latency_ms}ms</span>}
        </div>
      ))}
    </div>
  );
}

export default function TracePanel({ traces }: { traces: Trace[] }) {
  if (traces.length === 0) {
    return <p className="p-4 text-sm text-slate-500">No traces yet — send a query.</p>;
  }
  const [latest, ...rest] = traces;
  return (
    <div className="space-y-4 overflow-y-auto p-4">
      <div className="rounded-lg border border-indigo-500/40 bg-slate-900 p-3">
        <div className="mb-2 flex items-center justify-between">
          <span className="text-xs font-semibold uppercase tracking-wide text-indigo-300">
            Latest trace
          </span>
          <span className="font-mono text-[10px] text-slate-500">
            {latest.trace_id.slice(0, 8)}
          </span>
        </div>
        {latest.routing_reason && (
          <p className="mb-2 text-xs text-slate-400">routing: {latest.routing_reason}</p>
        )}
        <StepRow trace={latest} />
        <div className="mt-2 flex gap-3 border-t border-slate-800 pt-2 text-xs text-slate-400">
          <span>{latest.tokens_in + latest.tokens_out} tokens</span>
          <span>{latest.latency_ms}ms model time</span>
          {latest.retries > 0 && <span className="text-rose-300">{latest.retries} retries</span>}
        </div>
      </div>

      {rest.map((t) => (
        <details
          key={t.trace_id}
          className="rounded-lg border border-slate-800 bg-slate-900/60 p-3"
        >
          <summary className="cursor-pointer text-xs text-slate-400">
            <span className="font-mono">{t.trace_id.slice(0, 8)}</span>
            {" · "}
            {t.tier ?? "?"}
            {" · "}
            {t.tokens_in + t.tokens_out} tok
            {t.retries > 0 ? ` · ${t.retries} retries` : ""}
          </summary>
          <div className="mt-2">
            <StepRow trace={t} />
          </div>
        </details>
      ))}
    </div>
  );
}
