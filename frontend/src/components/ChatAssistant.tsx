import { useEffect, useRef, useState, type FormEvent } from "react";
import type { DesignSpec } from "../types";
import { chatAssistant } from "../api";

interface Msg { role: "user" | "assistant"; text: string; }

const SUGGESTIONS = [
  "What metal suits an engagement ring?",
  "Difference between halo and solitaire?",
  "What carat fits a $3k budget?",
  "How long does custom jewelry take?",
];

function Dots() {
  return (
    <div className="bubble-ai flex items-center gap-1.5" style={{ padding: ".7rem 1rem" }}>
      {[0, 1, 2].map(i => (
        <div key={i} className="w-1.5 h-1.5 rounded-full"
          style={{ background: "var(--gold)", animation: `bounce 1.2s ease-in-out ${i * .2}s infinite` }} />
      ))}
    </div>
  );
}

export function ChatAssistant({ designSpec }: { designSpec?: DesignSpec | null }) {
  const [msgs, setMsgs] = useState<Msg[]>([{
    role: "assistant",
    text: "Welcome to JewelAI. I'm your personal luxury jewelry consultant. Tell me about the piece you're imagining — I'll help bring it to life.",
  }]);
  const [input, setInput] = useState("");
  const [typing, setTyping] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: "smooth" }); }, [msgs, typing]);

  async function send(text: string) {
    if (!text.trim()) return;
    setMsgs(p => [...p, { role: "user", text: text.trim() }]);
    setInput("");
    setTyping(true);
    try {
      const history = msgs.map(m => ({ role: m.role, text: m.text }));
      const res = await chatAssistant(text.trim(), history, designSpec ?? undefined);
      setMsgs(p => [...p, { role: "assistant", text: res.reply }]);
    } catch {
      setMsgs(p => [...p, { role: "assistant", text: "I'm having trouble connecting. Please ensure the backend is running." }]);
    } finally {
      setTyping(false);
    }
  }

  function onSubmit(e: FormEvent) { e.preventDefault(); send(input); }
  function onKey(e: React.KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(input); }
  }

  return (
    <div className="flex flex-col" style={{ minHeight: 460 }}>
      {/* Header */}
      <div className="flex items-center gap-3 mb-4">
        <div className="w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0"
          style={{ background: "linear-gradient(135deg,#c9a84c,#9a7030)" }}>
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none">
            <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" fill="#080810" />
          </svg>
        </div>
        <div>
          <div className="label">JewelAI Consultant</div>
          <div style={{ fontSize: ".68rem", color: "var(--text-3)", fontFamily: "sans-serif" }}>Luxury jewelry advisor</div>
        </div>
        <div className="ml-auto flex items-center gap-1.5 px-2.5 py-1 rounded-full"
          style={{ background: "rgba(34,197,94,.09)", border: "1px solid rgba(34,197,94,.2)" }}>
          <div className="w-1.5 h-1.5 rounded-full" style={{ background: "#22c55e" }} />
          <span style={{ fontSize: ".58rem", color: "#22c55e", fontFamily: "sans-serif", letterSpacing: ".08em" }}>Online</span>
        </div>
      </div>

      {/* Messages */}
      <div className="flex flex-col gap-3 overflow-y-auto flex-1 mb-4" style={{ maxHeight: 300, paddingRight: ".25rem" }}>
        {msgs.map((m, i) => (
          <div key={i} className={`anim-up ${m.role === "user" ? "bubble-user" : "bubble-ai"}`}>
            {m.role === "assistant" && (
              <div className="mb-1.5" style={{ fontSize: ".58rem", color: "var(--gold)", fontFamily: "sans-serif", letterSpacing: ".12em", textTransform: "uppercase" }}>
                JewelAI
              </div>
            )}
            <p style={{ fontSize: ".875rem", lineHeight: 1.65, color: "var(--text-1)", fontFamily: "Georgia, serif" }}>{m.text}</p>
          </div>
        ))}
        {typing && <Dots />}
        <div ref={bottomRef} />
      </div>

      {/* Suggestions */}
      {msgs.length === 1 && (
        <div className="flex flex-wrap gap-2 mb-3">
          {SUGGESTIONS.map(s => (
            <button key={s} onClick={() => send(s)} className="btn-ghost" style={{ fontSize: ".62rem", padding: ".38rem .8rem" }}>{s}</button>
          ))}
        </div>
      )}

      {/* Input */}
      <form onSubmit={onSubmit} className="flex gap-2">
        <textarea value={input} onChange={e => setInput(e.target.value)} onKeyDown={onKey}
          rows={2} placeholder="Ask about metals, stones, sizing, or describe your vision..."
          className="input flex-1" style={{ fontSize: ".875rem", resize: "none" }} disabled={typing} />
        <button type="submit" disabled={typing || !input.trim()} className="btn-gold flex-shrink-0"
          style={{ padding: ".75rem 1.1rem", opacity: typing || !input.trim() ? .45 : 1 }}>
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none">
            <path d="M22 2L11 13M22 2L15 22l-4-9M22 2L2 9l9 4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </button>
      </form>
    </div>
  );
}
