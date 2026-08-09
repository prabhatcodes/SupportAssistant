import { useRef, useState } from "react";
import { sendQuery } from "../api";
import type { ChatMessage } from "../types";

const SESSION_ID = crypto.randomUUID();

interface Props {
  onQueryDone: () => void;
}

export default function Chat({ onQueryDone }: Props) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  async function submit() {
    const query = input.trim();
    if (!query || busy) return;
    setInput("");
    setBusy(true);
    setMessages((m) => [...m, { role: "user", text: query }]);
    try {
      const res = await sendQuery(query, SESSION_ID);
      setMessages((m) => [
        ...m,
        {
          role: "assistant",
          text: res.answer,
          sources: res.sources,
          escalated: res.escalated,
          traceId: res.trace_id,
          tier: res.tier,
        },
      ]);
    } catch (e) {
      setMessages((m) => [
        ...m,
        { role: "assistant", text: e instanceof Error ? e.message : "request failed" },
      ]);
    } finally {
      setBusy(false);
      onQueryDone();
      setTimeout(() => bottomRef.current?.scrollIntoView({ behavior: "smooth" }), 50);
    }
  }

  return (
    <div className="flex h-full flex-col">
      <div className="flex-1 space-y-4 overflow-y-auto p-4">
        {messages.length === 0 && (
          <div className="mt-16 text-center text-sm text-slate-500">
            <p className="mb-2 font-medium text-slate-400">Try asking:</p>
            <p>"What are the API rate limits on the Growth plan?"</p>
            <p>"Look up ticket 482 and summarize the three most similar resolved tickets"</p>
            <p>"How many tickets are open, by category?"</p>
          </div>
        )}
        {messages.map((msg, i) => (
          <div key={i} className={msg.role === "user" ? "flex justify-end" : "flex justify-start"}>
            <div
              className={
                msg.role === "user"
                  ? "max-w-[80%] rounded-2xl rounded-br-sm bg-indigo-600 px-4 py-2.5 text-sm"
                  : "max-w-[85%] rounded-2xl rounded-bl-sm bg-slate-800 px-4 py-2.5 text-sm"
              }
            >
              <p className="whitespace-pre-wrap">{msg.text}</p>
              {msg.role === "assistant" && (msg.tier || msg.escalated || msg.sources?.length) ? (
                <div className="mt-2 flex flex-wrap gap-1.5 border-t border-slate-700 pt-2">
                  {msg.tier && (
                    <span
                      className={
                        msg.tier === "pro"
                          ? "rounded bg-amber-500/20 px-1.5 py-0.5 text-[11px] text-amber-300"
                          : "rounded bg-emerald-500/20 px-1.5 py-0.5 text-[11px] text-emerald-300"
                      }
                    >
                      {msg.tier}
                    </span>
                  )}
                  {msg.escalated && (
                    <span className="rounded bg-rose-500/20 px-1.5 py-0.5 text-[11px] text-rose-300">
                      escalated
                    </span>
                  )}
                  {msg.sources?.map((s) => (
                    <span
                      key={s}
                      className="rounded bg-slate-700 px-1.5 py-0.5 text-[11px] text-slate-300"
                    >
                      {s}
                    </span>
                  ))}
                </div>
              ) : null}
            </div>
          </div>
        ))}
        {busy && <div className="text-sm text-slate-500">thinking…</div>}
        <div ref={bottomRef} />
      </div>
      <div className="border-t border-slate-800 p-3">
        <div className="flex gap-2">
          <input
            className="flex-1 rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm outline-none focus:border-indigo-500"
            placeholder="Ask about tickets, billing, the API…"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && submit()}
            disabled={busy}
          />
          <button
            onClick={submit}
            disabled={busy || !input.trim()}
            className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium disabled:opacity-40"
          >
            Send
          </button>
        </div>
      </div>
    </div>
  );
}
