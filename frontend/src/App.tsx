import { useCallback, useEffect, useState } from "react";
import { fetchRecent, fetchSummary } from "./api";
import Chat from "./components/Chat";
import Metrics from "./components/Metrics";
import TracePanel from "./components/TracePanel";
import type { Summary, Trace } from "./types";

export default function App() {
  const [traces, setTraces] = useState<Trace[]>([]);
  const [summary, setSummary] = useState<Summary | null>(null);

  const refresh = useCallback(async () => {
    try {
      const [recent, sum] = await Promise.all([fetchRecent(), fetchSummary()]);
      setTraces(recent);
      setSummary(sum);
    } catch {
      // backend not up yet; the poll will catch up
    }
  }, []);

  useEffect(() => {
    refresh();
    const id = setInterval(refresh, 3000);
    return () => clearInterval(id);
  }, [refresh]);

  return (
    <div className="flex h-screen flex-col">
      <header className="flex items-center justify-between border-b border-slate-800 px-4 py-2.5">
        <h1 className="text-sm font-semibold">
          Beacon Support Assistant
          <span className="ml-2 font-normal text-slate-500">supervisor / worker demo</span>
        </h1>
        <span className="text-xs text-slate-500">telemetry refreshes every 3s</span>
      </header>
      <div className="grid min-h-0 flex-1 grid-cols-1 lg:grid-cols-[1fr_420px]">
        <main className="min-h-0 border-r border-slate-800">
          <Chat onQueryDone={refresh} />
        </main>
        <aside className="flex min-h-0 flex-col">
          <div className="min-h-0 flex-1 overflow-hidden">
            <TracePanel traces={traces} />
          </div>
          <Metrics summary={summary} />
        </aside>
      </div>
    </div>
  );
}
