import { useEffect, useState } from "react";
import { AGENT_NAMES } from "../labels.js";

const VIA = { mcp: "MCP", gemini: "Gemini", python: "Python", model: "Model" };
const STATUS_ICON = { ok: "✓", fallback: "↺", error: "✕", skipped: "–", blocked: "⛔" };

function ViaBadge({ via }) {
  return <span className={`badge via-${via}`}>{VIA[via] || via}</span>;
}

/** While the agent works: the steps we expect, lit up one by one (labelled as expected, not real). */
function Waiting({ expected }) {
  const [i, setI] = useState(0);
  useEffect(() => {
    const t = setInterval(() => setI((n) => Math.min(n + 1, expected.length - 1)), 2600);
    return () => clearInterval(t);
  }, [expected.length]);
  return (
    <>
      <p className="muted small">
        <span className="ur">ایجنٹ کام کر رہا ہے، 15 سے 40 سیکنڈ لگ سکتے ہیں۔</span> The agent is working (15–40 s).
        These are the steps it usually takes; the real log appears when it finishes.
      </p>
      <ol className="steps waiting">
        {expected.map((s, n) => (
          <li key={n} className={n < i ? "done" : n === i ? "now" : "todo"}>
            <span className="step-icon">{n < i ? "•" : n === i ? <span className="spin" /> : "○"}</span>
            <div className="step-main">
              <div className="step-top">
                <b>{AGENT_NAMES[s.agent]}</b>
                <code>{s.tool}</code>
                <ViaBadge via={s.via} />
              </div>
              <div className="step-detail ur">{s.ur}</div>
            </div>
          </li>
        ))}
      </ol>
    </>
  );
}

/** Every step of the run, with an MCP badge on each MCP tool call. */
export default function StepsCard({ steps, waiting, expected, gemini }) {
  const mcp = (steps || []).filter((s) => s.via === "mcp").length;
  return (
    <section className="card steps-card">
      <div className="card-head">
        <h2 className="card-title">
          <span className="ur">ایجنٹ نے کیا کیا</span> <small>Agent steps</small>
        </h2>
        {!waiting && steps && (
          <span className="muted small">
            {steps.length} steps · {mcp} MCP{gemini ? ` · ${gemini} Gemini calls` : ""}
          </span>
        )}
      </div>
      {waiting ? (
        <Waiting expected={expected} />
      ) : (
        <ol className="steps">
          {steps.map((s, n) => (
            <li key={n} className={`st-${s.status}${s.via === "mcp" ? " is-mcp" : ""}`}>
              <span className="step-icon" title={s.status}>{STATUS_ICON[s.status] || "•"}</span>
              <div className="step-main">
                <div className="step-top">
                  <b>{AGENT_NAMES[s.agent] || s.agent}</b>
                  <code>{s.tool}</code>
                  <ViaBadge via={s.via} />
                  {s.status !== "ok" && <span className={`badge st-badge st-${s.status}`}>{s.status}</span>}
                  {s.by && s.by !== "adk" && <span className="badge by">{s.by}</span>}
                  <span className="ms">{s.ms >= 1000 ? `${(s.ms / 1000).toFixed(1)} s` : `${s.ms} ms`}</span>
                </div>
                {s.detail_en && <div className="step-detail">{s.detail_en}</div>}
              </div>
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}
