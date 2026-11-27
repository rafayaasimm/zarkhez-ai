/** English / Urdu switch. English is the default; Urdu mode shows the Urdu (Nastaliq) text first. */
export default function LangSwitch({ lang, onLang, className = "" }) {
  return (
    <div className={`seg lang-switch ${className}`} role="radiogroup" aria-label="Language">
      <button type="button" role="radio" aria-checked={lang === "en"} className={lang === "en" ? "seg-btn on" : "seg-btn"} onClick={() => onLang("en")}>
        English
      </button>
      <button type="button" role="radio" aria-checked={lang === "ur"} lang="ur" className={lang === "ur" ? "seg-btn on" : "seg-btn"} onClick={() => onLang("ur")}>
        <span className="ur keep-ur">اردو</span>
      </button>
    </div>
  );
}
