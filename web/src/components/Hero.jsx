import LangSwitch from "./LangSwitch.jsx";

/** Short landing hero above the app: name, one-line pitch, and "Try it" (scrolls to the app). */
export default function Hero({ lang, onLang }) {
  function tryIt() {
    const el = document.getElementById("app");
    if (!el) return;
    const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    el.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "start" });
    // Move keyboard / screen-reader focus to the app too.
    el.focus({ preventScroll: true });
  }

  return (
    <section className="hero" aria-labelledby="hero-title">
      <div className="hero-sky" aria-hidden="true" />
      <svg className="hero-field" aria-hidden="true" viewBox="0 0 400 120" preserveAspectRatio="none">
        <defs>
          <linearGradient id="hf" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#c9a54e" stopOpacity="0.55" />
            <stop offset="1" stopColor="#0c0d0a" stopOpacity="1" />
          </linearGradient>
        </defs>
        <path d="M0 58 C80 40 160 70 240 52 S360 38 400 50 V120 H0Z" fill="#2c3d1f" opacity="0.9" />
        <path d="M0 78 C90 62 170 88 260 72 S360 62 400 70 V120 H0Z" fill="url(#hf)" />
      </svg>

      <LangSwitch lang={lang} onLang={onLang} className="hero-lang" />
      <div className="hero-inner">
        <p className="eyebrow">
          <span className="ur">زرخیز: کسان کا مددگار</span>
          <span className="eyebrow-en">Wheat &amp; rice · Chiniot · Faisalabad</span>
        </p>
        <h1 id="hero-title" className="hero-title">
          Zarkhez <em>AI</em>
        </h1>
        <p className="hero-pitch">
          Ask about water, a sick leaf or a spray bottle <em>in Urdu</em>, and get an answer you can hear.
        </p>
        <p className="hero-pitch-ur ur" dir="rtl">
          اردو میں پوچھیں: پانی، بیمار پتا یا اسپرے کی بوتل۔ جواب سن بھی سکتے ہیں۔
        </p>
        <button type="button" className="cta" onClick={tryIt}>
          <span className="ur">آزمائیں</span> Try it <span aria-hidden="true">↓</span>
        </button>

        <dl className="hero-stats">
          <div>
            <dt>3</dt>
            <dd>checks: water, leaf, spray</dd>
          </div>
          <div>
            <dt>7-day</dt>
            <dd>live weather for your farm</dd>
          </div>
          <div>
            <dt>Urdu</dt>
            <dd>voice in, voice out</dd>
          </div>
        </dl>
      </div>
    </section>
  );
}
