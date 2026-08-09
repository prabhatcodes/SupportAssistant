import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import type { Summary } from "../types";

function Stat({ label, value, accent }: { label: string; value: string; accent?: boolean }) {
  return (
    <div className="rounded-lg border border-slate-800 bg-slate-900/60 p-3">
      <p className="text-[11px] uppercase tracking-wide text-slate-500">{label}</p>
      <p className={`mt-1 text-lg font-semibold ${accent ? "text-emerald-300" : ""}`}>{value}</p>
    </div>
  );
}

export default function Metrics({ summary }: { summary: Summary | null }) {
  if (!summary) return null;

  const split = [
    { name: "flash", value: summary.flash.calls },
    { name: "pro", value: summary.pro.calls },
  ];
  const hasCalls = summary.flash.calls + summary.pro.calls > 0;

  return (
    <div className="border-t border-slate-800 p-4">
      <div className="mb-3 grid grid-cols-2 gap-2">
        <Stat label="Queries" value={String(summary.total_queries)} />
        <Stat
          label="Avg answer latency"
          value={
            summary.avg_compose_latency_ms != null
              ? `${Math.round(summary.avg_compose_latency_ms)}ms`
              : "–"
          }
        />
        <Stat label="Session cost" value={`$${summary.estimated_cost_usd.toFixed(4)}`} />
        <Stat label="Saved vs all-pro" value={`$${summary.cost_saved_usd.toFixed(4)}`} accent />
      </div>
      {hasCalls && (
        <div className="flex items-center gap-2">
          <div className="h-28 w-28">
            <ResponsiveContainer>
              <PieChart>
                <Pie data={split} dataKey="value" innerRadius={26} outerRadius={44} strokeWidth={0}>
                  <Cell fill="#34d399" />
                  <Cell fill="#fbbf24" />
                </Pie>
                <Tooltip
                  contentStyle={{
                    background: "#0f172a",
                    border: "1px solid #334155",
                    fontSize: 12,
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="text-xs text-slate-400">
            <p>
              <span className="mr-1 inline-block h-2 w-2 rounded-full bg-emerald-400" />
              flash: {summary.flash.calls} calls
            </p>
            <p>
              <span className="mr-1 inline-block h-2 w-2 rounded-full bg-amber-400" />
              pro: {summary.pro.calls} calls
            </p>
            {summary.escalations > 0 && (
              <p className="mt-1 text-rose-300">{summary.escalations} escalations</p>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
