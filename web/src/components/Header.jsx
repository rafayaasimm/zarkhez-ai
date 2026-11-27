import { CROPS, STAGES, PLACES } from "../labels.js";
import LangSwitch from "./LangSwitch.jsx";

/** Top bar: crop (wheat / rice), crop stage and place. */
export default function Header({ lang, onLang, crop, stage, placeId, gps, onCrop, onStage, onPlace }) {
  return (
    <header className="header">
      <div className="brand">
        <svg className="logo" aria-hidden="true" viewBox="0 0 32 32">
          <path d="M16 3 L29 28 H21.5 L16 17 L10.5 28 H3 Z" fill="currentColor" />
          <path d="M16 21 v8" stroke="currentColor" strokeWidth="2" />
        </svg>
        <div>
          <div className="brand-name">Zarkhez AI</div>
          <div className="brand-sub ur">زرخیز: کسان کا مددگار</div>
        </div>
      </div>

      <LangSwitch lang={lang} onLang={onLang} />

      <div className="controls">
        <div className="seg" role="radiogroup" aria-label="Crop">
          {Object.entries(CROPS).map(([id, c]) => (
            <button
              key={id}
              type="button"
              role="radio"
              aria-checked={crop === id}
              className={crop === id ? "seg-btn on" : "seg-btn"}
              onClick={() => onCrop(id)}
            >
              <span className="ur">{c.ur}</span> <small>{c.en}</small>
            </button>
          ))}
        </div>

        <label className="field">
          <span className="field-label">
            <span className="ur">مرحلہ</span> Stage
          </span>
          <select value={stage} onChange={(e) => onStage(e.target.value)}>
            {STAGES[crop].map((s) => (
              <option key={s.id} value={s.id}>
                {s.ur} · {s.en}
              </option>
            ))}
          </select>
        </label>

        <label className="field">
          <span className="field-label">
            <span className="ur">جگہ</span> Place
          </span>
          <select value={placeId} onChange={(e) => onPlace(e.target.value)}>
            {PLACES.map((p) => (
              <option key={p.id} value={p.id}>
                {p.ur} · {p.en}
              </option>
            ))}
          </select>
        </label>
      </div>
      {gps && (
        <div className="gps-note">
          📍 GPS {gps.lat.toFixed(4)}, {gps.lon.toFixed(4)} <span className="ur">(آپ کی لوکیشن)</span>
        </div>
      )}
    </header>
  );
}
