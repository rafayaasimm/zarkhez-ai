import { Suspense, lazy, useEffect, useMemo, useState } from "react";
import Hero from "./components/Hero.jsx";
import Header from "./components/Header.jsx";
import ChatPanel from "./components/ChatPanel.jsx";
import VerdictCard from "./components/VerdictCard.jsx";
import LeafCard from "./components/LeafCard.jsx";
import SprayCard from "./components/SprayCard.jsx";
import StepsCard from "./components/StepsCard.jsx";
import ReportCard from "./components/ReportCard.jsx";
import { analyze, demoList, demoRun } from "./api.js";
import { PLACES, STAGES, expectedSteps } from "./labels.js";

// The chart library is big; load it only when there is a forecast to show (faster first load on phones).
const WeatherChart = lazy(() => import("./components/WeatherChart.jsx"));

function load(key, fallback) {
  try {
    return localStorage.getItem(key) || fallback;
  } catch {
    return fallback;
  }
}
function save(key, value) {
  try {
    localStorage.setItem(key, value);
  } catch {
    /* private mode: settings are just not remembered */
  }
}

export default function App() {
  // Language: English by default; "ur" shows the Urdu text too (Urdu first). Remembered on this phone.
  const [lang, setLang] = useState(() => (load("zk.lang", "en") === "ur" ? "ur" : "en"));
  const [crop, setCrop] = useState(() => (load("zk.crop", "wheat") === "rice" ? "rice" : "wheat"));
  const [stage, setStage] = useState(() => load("zk.stage", "tillering"));
  const [placeId, setPlaceId] = useState(() => load("zk.place", "farm"));
  const [gps, setGps] = useState(null);
  const [locating, setLocating] = useState(false);

  const [busy, setBusy] = useState(false);
  const [expected, setExpected] = useState([]);
  const [result, setResult] = useState(null);
  const [sample, setSample] = useState(null); // name of a saved demo run on screen
  const [error, setError] = useState(null);
  const [notice, setNotice] = useState(null);
  const [demos, setDemos] = useState([]);
  const [resetKey, setResetKey] = useState(0);

  const place = PLACES.find((p) => p.id === placeId) || PLACES[0];

  // Keep the stage valid for the chosen crop.
  useEffect(() => {
    if (!STAGES[crop].some((s) => s.id === stage)) setStage(STAGES[crop][1].id);
  }, [crop, stage]);
  useEffect(() => {
    save("zk.lang", lang);
    document.documentElement.dataset.lang = lang;
    document.documentElement.lang = lang;
  }, [lang]);
  useEffect(() => save("zk.crop", crop), [crop]);
  useEffect(() => save("zk.stage", stage), [stage]);
  useEffect(() => save("zk.place", placeId), [placeId]);

  useEffect(() => {
    demoList()
      .then((d) => setDemos(d.demos || []))
      .catch(() => setDemos([]));
  }, []);

  useEffect(() => {
    if (!notice) return;
    const t = setTimeout(() => setNotice(null), 6000);
    return () => clearTimeout(t);
  }, [notice]);

  function locate() {
    if (!window.isSecureContext || !navigator.geolocation) {
      setNotice({
        en: `Location needs a secure (https) page. Using ${place.en} instead.`,
        ur: `لوکیشن کے لیے محفوظ صفحہ چاہیے۔ ${place.ur} کا موسم استعمال ہوگا۔`,
      });
      return;
    }
    setLocating(true);
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setLocating(false);
        setGps({ lat: pos.coords.latitude, lon: pos.coords.longitude });
      },
      () => {
        setLocating(false);
        setGps(null);
        setNotice({
          en: `Could not get your location. Using ${place.en} instead.`,
          ur: `آپ کی لوکیشن نہیں ملی۔ ${place.ur} کا موسم استعمال ہوگا۔`,
        });
      },
      { enableHighAccuracy: false, timeout: 10000, maximumAge: 600000 }
    );
  }

  async function send({ text, audio, leaf, bottle }) {
    setBusy(true);
    setError(null);
    setResult(null);
    setSample(null);
    setExpected(expectedSteps({ hasVoiceOrText: !!(audio || text.trim()), hasLeaf: !!leaf, hasBottle: !!bottle }));
    const where = gps || place;
    try {
      const out = await analyze({
        crop,
        stage,
        place: gps ? "GPS" : place.en,
        lat: Number(where.lat.toFixed(5)),
        lon: Number(where.lon.toFixed(5)),
        text,
        audio,
        leaf,
        bottle,
      });
      setResult(out);
      setResetKey((k) => k + 1);
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  }

  async function showDemo(name) {
    if (!name) return;
    setError(null);
    try {
      setResult(await demoRun(name));
      setSample(name);
    } catch (e) {
      setError(e);
    }
  }

  function addSteps(steps, warnings) {
    setResult((r) => r && { ...r, steps: [...r.steps, ...steps], warnings: [...new Set([...(r.warnings || []), ...warnings])] });
  }

  const hasResult = !!result && !busy;
  const showSteps = busy || hasResult;
  const leafOrSpray = useMemo(() => hasResult && (result.leaf || result.spray || result.bottle || result.water), [hasResult, result]);

  return (
    <>
    <Hero lang={lang} onLang={setLang} />
    <div className="app" id="app" tabIndex={-1}>
      <Header
        lang={lang}
        onLang={setLang}
        crop={crop}
        stage={stage}
        placeId={placeId}
        gps={gps}
        onCrop={setCrop}
        onStage={setStage}
        onPlace={(id) => {
          setPlaceId(id);
          setGps(null);
        }}
      />

      {notice && (
        <div className="toast" role="status">
          <span className="ur">{notice.ur}</span> <small>{notice.en}</small>
        </div>
      )}

      <main className="layout">
        <div className="col col-left">
          <div className="o-chat">
            <ChatPanel
              key={resetKey}
              busy={busy}
              onSend={send}
              onLocate={locate}
              locating={locating}
              gps={gps}
              onNotice={setNotice}
            />
          </div>
          {showSteps && (
            <div className="o-steps">
              <StepsCard steps={result?.steps} waiting={busy} expected={expected} gemini={result?.gemini_calls} />
            </div>
          )}
        </div>

        <div className="col col-right">
          {error && (
            <div className="o-verdict">
              <section className="card error-card" role="alert">
                <h2 className="card-title">⚠ <span className="ur">معذرت</span> <small>Sorry</small></h2>
                <p className="ur reply-ur" dir="rtl">{error.ur}</p>
                <p>{error.en || String(error)}</p>
              </section>
            </div>
          )}

          {sample && hasResult && (
            <div className="o-verdict sample-banner">
              <b>Saved sample run</b> ({sample}): a real answer recorded earlier, not a live answer for your question.{" "}
              <button type="button" className="link-btn" onClick={() => { setResult(null); setSample(null); }}>Close</button>
            </div>
          )}

          {hasResult && (
            <div className="o-verdict">
              <VerdictCard result={result} sample={!!sample} />
            </div>
          )}

          {leafOrSpray && (
            <>
              {result.leaf && (
                <div className="o-leaf">
                  <LeafCard leaf={result.leaf} markedUrl={result.leaf_marked_url} />
                </div>
              )}
              <div className="o-spray">
                <SprayCard spray={result.spray} bottle={result.bottle} water={result.water} />
              </div>
              <div className="o-weather">
                <Suspense fallback={<section className="card muted">Loading chart…</section>}>
                  <WeatherChart water={result.water} />
                </Suspense>
              </div>
            </>
          )}

          {hasResult && (
            <div className="o-report">
              <ReportCard
                key={result.run_id}
                runId={result.run_id}
                existingPath={result.report_path}
                sample={!!sample}
                onSteps={addSteps}
              />
            </div>
          )}

          {!result && !busy && !error && (
            <div className="o-verdict">
              <section className="card empty">
                <p className="ur reply-ur" dir="rtl">
                  بٹن دبا کر اپنا سوال بولیں، پتے یا بوتل کی تصویر لگائیں، پھر بھیجیں۔
                </p>
                <p className="muted">
                  Hold the mic and ask about water, a sick leaf or a spray bottle. Add photos, then press Send.
                </p>
              </section>
            </div>
          )}
        </div>
      </main>

      <footer className="footer">
        {demos.length > 0 && (
          <label className="field demo-pick">
            <span className="field-label">Saved sample runs (recorded earlier, not live)</span>
            <select value="" onChange={(e) => showDemo(e.target.value)} disabled={busy}>
              <option value="">Choose a sample…</option>
              {demos.map((d) => (
                <option key={d} value={d}>{d.replace(/_/g, " ")}</option>
              ))}
            </select>
          </label>
        )}
        <p className="muted small">
          <span className="ur">یہ مشورہ ہے، حتمی فیصلہ نہیں۔ دوا کے لیے لیبل اور زرعی افسر کی بات مانیں۔</span>{" "}
          Advice only. For any spray, follow the label and your agriculture officer.
        </p>
      </footer>
    </div>
    </>
  );
}
