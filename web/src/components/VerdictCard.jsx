import { useEffect, useRef, useState } from "react";
import { WATER } from "../labels.js";

/** The main answer: Urdu reply (text + voice), English line, water decision and warnings. */
export default function VerdictCard({ result, sample }) {
  const { reply, water, audio_url: audioUrl, warnings = [], mode } = result;
  const audioRef = useRef(null);
  const [needTap, setNeedTap] = useState(false);
  const [audioFailed, setAudioFailed] = useState(false);

  // Try to play the voice reply once it arrives. Phones may block autoplay: then show a play button.
  useEffect(() => {
    setNeedTap(false);
    setAudioFailed(false);
    const el = audioRef.current;
    if (!el || !audioUrl || sample) return;
    el.play().catch(() => setNeedTap(true));
  }, [audioUrl, sample]);

  const w = water && WATER[water.decision];

  return (
    <section className="card verdict">
      <div className="card-head">
        <h2 className="card-title">
          <span className="ur">مشورہ</span> <small>Advice</small>
        </h2>
        <span className={mode === "adk" ? "pill pill-agent" : "pill pill-warn"}>
          {mode === "adk" ? "ADK agent" : "Fallback pipeline"}
        </span>
      </div>

      {reply ? (
        <>
          <p className="reply-ur ur" dir="rtl">{reply.urdu}</p>
          <p className="reply-en">{reply.english}</p>
        </>
      ) : (
        <p className="muted">No reply text was produced.</p>
      )}

      {audioUrl ? (
        <div className="voice-reply">
          <audio ref={audioRef} controls preload="auto" src={audioUrl} onError={() => setAudioFailed(true)} />
          {needTap && !audioFailed && (
            <button type="button" className="play-btn" onClick={() => audioRef.current?.play()}>
              ▶ <span className="ur">جواب سنیں</span> <small>Play the answer</small>
            </button>
          )}
          {audioFailed && (
            <p className="muted small">
              <span className="ur">آواز والی فائل نہیں ملی۔</span> The voice file could not be loaded.
            </p>
          )}
        </div>
      ) : (
        <p className="muted small">
          <span className="ur">اس بار آواز والا جواب نہیں بن سکا، اوپر لکھا جواب پڑھیں۔</span> No voice reply this time (text only).
        </p>
      )}

      {w && (
        <div className={`chip tone-${w.tone}`}>
          💧 <span className="ur">{w.ur}</span> <small>{w.en}</small>
        </div>
      )}

      {warnings.length > 0 && (
        <details className="warnings">
          <summary>
            ⚠ {warnings.length} note{warnings.length > 1 ? "s" : ""} <span className="ur">(تنبیہ)</span>
          </summary>
          <ul>
            {warnings.map((x, i) => (
              <li key={i}>{x}</li>
            ))}
          </ul>
        </details>
      )}
    </section>
  );
}
