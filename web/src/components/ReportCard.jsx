import { useState } from "react";
import { makeReport } from "../api.js";

/** "Report bana doon?" The evidence report is written only after the farmer says yes. */
export default function ReportCard({ runId, existingPath, sample, onSteps }) {
  const [state, setState] = useState(existingPath ? "done" : "ask"); // ask | busy | done | no | error
  const [path, setPath] = useState(existingPath || null);
  const [error, setError] = useState(null);

  async function yes() {
    setState("busy");
    setError(null);
    try {
      const out = await makeReport(runId);
      setPath(out.report_path);
      setState("done");
      onSteps(out.steps || [], out.warnings || []);
    } catch (e) {
      setError(e);
      setState("error");
    }
  }

  return (
    <section className="card report">
      <h2 className="card-title">
        <span className="ur">رپورٹ</span> <small>Evidence report</small>
      </h2>
      {state === "ask" || state === "error" ? (
        <>
          <p className="ask">
            <span className="ur">زرعی افسر کے لیے رپورٹ بنا دوں؟</span>
            <small>Report bana doon? (for the agriculture officer)</small>
          </p>
          {sample && <p className="muted small">This is a saved sample run: a new report will be written for it on the server.</p>}
          <div className="yes-no">
            <button type="button" className="send-btn" onClick={yes}>
              <span className="ur">ہاں</span> <small>Haan</small>
            </button>
            <button type="button" className="ghost-btn" onClick={() => setState("no")}>
              <span className="ur">نہیں</span> <small>Nahi</small>
            </button>
          </div>
          {error && (
            <div className="error small">
              <span className="ur">{error.ur}</span> {error.en}
            </div>
          )}
        </>
      ) : state === "busy" ? (
        <p className="muted">
          <span className="spin" /> <span className="ur">رپورٹ لکھی جا رہی ہے…</span> Writing the report (file-system MCP)…
        </p>
      ) : state === "done" ? (
        <p className="good-text">
          ✓ <span className="ur">رپورٹ تیار ہے۔</span> Report saved: <code>{path}</code>
        </p>
      ) : (
        <p className="muted">
          <span className="ur">ٹھیک ہے، رپورٹ نہیں بنائی۔</span> OK, no report.{" "}
          <button type="button" className="link-btn" onClick={() => setState("ask")}>Change</button>
        </p>
      )}
    </section>
  );
}
