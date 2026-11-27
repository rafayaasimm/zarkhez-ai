// Calls to the Zarkhez AI API. Always relative URLs, so the same build works
// behind the Vite proxy, on the PC over the LAN, and on Cloud Run.

/** Error with a friendly Urdu + English message for the screen. */
export class FriendlyError extends Error {
  constructor(en, ur, code = "client") {
    super(en);
    this.en = en;
    this.ur = ur;
    this.code = code;
  }
}

const NETWORK = new FriendlyError(
  "Could not reach the Zarkhez server. Check the internet and try again.",
  "زرخیز سرور سے رابطہ نہیں ہو سکا۔ انٹرنیٹ دیکھیں اور دوبارہ کوشش کریں۔",
  "network"
);
const TIMEOUT = new FriendlyError(
  "The answer took too long. Please try again.",
  "جواب میں بہت دیر لگ گئی۔ براہ کرم دوبارہ کوشش کریں۔",
  "timeout"
);

/** fetch + JSON, turning the API's {error:{message_en,message_ur}} into FriendlyError. */
async function call(url, options = {}, timeoutMs = 120000) {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  let res;
  try {
    res = await fetch(url, { ...options, signal: ctrl.signal });
  } catch (e) {
    throw e.name === "AbortError" ? TIMEOUT : NETWORK;
  } finally {
    clearTimeout(timer);
  }
  let body = null;
  try {
    body = await res.json();
  } catch {
    /* not JSON (e.g. a proxy error page) */
  }
  if (!res.ok) {
    const err = body && body.error;
    if (err && err.message_en) throw new FriendlyError(err.message_en, err.message_ur || "", err.code);
    if (res.status === 502 || res.status === 503 || res.status === 504) throw NETWORK;
    throw new FriendlyError(
      `Something went wrong (HTTP ${res.status}). Please try again.`,
      "کچھ خرابی ہوئی۔ براہ کرم دوبارہ کوشش کریں۔",
      `http_${res.status}`
    );
  }
  if (!body) throw new FriendlyError("The server sent an empty answer.", "سرور سے خالی جواب آیا۔", "empty");
  return body;
}

/** POST /api/analyze (multipart). fields: crop, stage, place, lat, lon, text; files: audio, leaf, bottle. */
export function analyze({ crop, stage, place, lat, lon, text, audio, leaf, bottle }) {
  const fd = new FormData();
  fd.append("crop", crop);
  if (stage) fd.append("stage", stage);
  if (place) fd.append("place", place);
  if (lat != null && lon != null) {
    fd.append("lat", String(lat));
    fd.append("lon", String(lon));
  }
  if (text && text.trim()) fd.append("text", text.trim());
  if (audio) fd.append("audio", audio.blob, audio.name);
  if (leaf) fd.append("leaf", leaf, leaf.name || "leaf.jpg");
  if (bottle) fd.append("bottle", bottle, bottle.name || "bottle.jpg");
  return call("/api/analyze", { method: "POST", body: fd }, 180000);
}

/** POST /api/report/{run_id}: the farmer said yes, write the evidence report. */
export function makeReport(runId) {
  return call(`/api/report/${encodeURIComponent(runId)}`, { method: "POST" }, 60000);
}

export function health() {
  return call("/api/health", {}, 10000);
}

export function demoList() {
  return call("/api/demo", {}, 10000);
}

export function demoRun(name) {
  return call(`/api/demo/${encodeURIComponent(name)}`, {}, 10000);
}
