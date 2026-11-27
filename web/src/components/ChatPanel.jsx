import { useEffect, useRef, useState } from "react";

const MAX_RECORD_MS = 60000;
const MIN_RECORD_MS = 700;

/** Pick a recording format the browser supports (Chrome/Android: webm, Safari/iPhone: mp4). */
function pickMime() {
  if (typeof MediaRecorder === "undefined") return null;
  const options = ["audio/webm;codecs=opus", "audio/webm", "audio/mp4", "audio/ogg;codecs=opus"];
  return options.find((m) => MediaRecorder.isTypeSupported?.(m)) || "";
}

function extFor(mime) {
  if (mime.includes("mp4")) return "m4a";
  if (mime.includes("ogg")) return "ogg";
  return "webm";
}

/**
 * Shrink big phone photos before upload (max 2048 px, JPEG). This keeps the
 * upload under the 8 MB API limit on slow connections and turns HEIC into JPEG
 * where the browser can read it. Small JPEG/PNG/WEBP files are sent as they are.
 */
async function preparePhoto(file, name) {
  const okType = /^image\/(jpeg|png|webp)$/.test(file.type);
  if (okType && file.size <= 2.5 * 1024 * 1024) return file;
  try {
    const bmp = await createImageBitmap(file);
    const scale = Math.min(1, 2048 / Math.max(bmp.width, bmp.height));
    const canvas = document.createElement("canvas");
    canvas.width = Math.round(bmp.width * scale);
    canvas.height = Math.round(bmp.height * scale);
    canvas.getContext("2d").drawImage(bmp, 0, 0, canvas.width, canvas.height);
    const blob = await new Promise((r) => canvas.toBlob(r, "image/jpeg", 0.9));
    if (!blob) return file;
    return new File([blob], `${name}.jpg`, { type: "image/jpeg" });
  } catch {
    return file; // the API will answer with a friendly "not a photo" message if needed
  }
}

function PhotoInput({ id, ur, en, file, onFile }) {
  const [url, setUrl] = useState(null);
  useEffect(() => {
    if (!file) return setUrl(null);
    const u = URL.createObjectURL(file);
    setUrl(u);
    return () => URL.revokeObjectURL(u);
  }, [file]);

  return (
    <div className="photo">
      {url ? (
        <div className="photo-preview">
          <img src={url} alt={en} />
          <button type="button" className="photo-x" onClick={() => onFile(null)} aria-label={`Remove ${en}`}>
            ✕
          </button>
          <span className="photo-tag">
            <span className="ur">{ur}</span>
          </span>
        </div>
      ) : (
        <label className="photo-add" htmlFor={id}>
          <span className="photo-icon" aria-hidden="true">{id === "leaf-input" ? "🍃" : "🧴"}</span>
          <span className="ur">{ur}</span>
          <small>{en}</small>
        </label>
      )}
      <input
        id={id}
        type="file"
        accept="image/*"
        capture="environment"
        hidden
        onChange={async (e) => {
          const f = e.target.files && e.target.files[0];
          e.target.value = "";
          if (f) onFile(await preparePhoto(f, id.replace("-input", "")));
        }}
      />
    </div>
  );
}

/**
 * Input area: hold-to-record voice, leaf + bottle photos, text box,
 * use-my-location and the send button.
 */
export default function ChatPanel({ busy, onSend, onLocate, locating, gps, onNotice }) {
  const [text, setText] = useState("");
  const [leaf, setLeaf] = useState(null);
  const [bottle, setBottle] = useState(null);
  const [audio, setAudio] = useState(null); // {blob, name, url, ms}
  const [recording, setRecording] = useState(false);
  const [elapsed, setElapsed] = useState(0);
  const rec = useRef(null); // {mr, stream, chunks, start, timer, tick}

  useEffect(() => () => audio && URL.revokeObjectURL(audio.url), [audio]);

  async function startRec(e) {
    e.preventDefault();
    if (busy || rec.current) return;
    if (!window.isSecureContext || !navigator.mediaDevices?.getUserMedia) {
      onNotice({
        en: "Voice recording needs a secure (https) page. Please type your question instead.",
        ur: "آواز ریکارڈ کرنے کے لیے محفوظ (https) صفحہ چاہیے۔ ابھی سوال لکھ کر بھیجیں۔",
      });
      return;
    }
    const mime = pickMime();
    if (mime === null) {
      onNotice({ en: "This browser cannot record voice. Please type instead.", ur: "یہ براؤزر آواز ریکارڈ نہیں کر سکتا۔ لکھ کر بھیجیں۔" });
      return;
    }
    const state = { chunks: [], start: Date.now(), cancelled: false };
    rec.current = state;
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      if (state.cancelled) {
        stream.getTracks().forEach((t) => t.stop());
        rec.current = null;
        return;
      }
      const mr = new MediaRecorder(stream, mime ? { mimeType: mime } : undefined);
      state.mr = mr;
      state.stream = stream;
      state.start = Date.now();
      mr.ondataavailable = (ev) => ev.data && ev.data.size && state.chunks.push(ev.data);
      mr.onstop = () => {
        stream.getTracks().forEach((t) => t.stop());
        const ms = Date.now() - state.start;
        const type = mr.mimeType || mime || "audio/webm";
        if (ms < MIN_RECORD_MS || !state.chunks.length) {
          onNotice({ en: "Hold the button while you speak.", ur: "بولتے وقت بٹن دبا کر رکھیں۔" });
          return;
        }
        const blob = new Blob(state.chunks, { type });
        setAudio((old) => {
          if (old) URL.revokeObjectURL(old.url);
          return { blob, name: `voice.${extFor(type)}`, url: URL.createObjectURL(blob), ms };
        });
      };
      mr.start(250);
      setRecording(true);
      setElapsed(0);
      state.tick = setInterval(() => setElapsed(Date.now() - state.start), 200);
      state.timer = setTimeout(stopRec, MAX_RECORD_MS);
    } catch {
      rec.current = null;
      onNotice({
        en: "Microphone permission was refused. Allow the microphone, or type your question.",
        ur: "مائیک کی اجازت نہیں ملی۔ مائیک کی اجازت دیں یا سوال لکھ کر بھیجیں۔",
      });
    }
  }

  function stopRec() {
    const state = rec.current;
    if (!state) return;
    rec.current = null;
    state.cancelled = true;
    clearInterval(state.tick);
    clearTimeout(state.timer);
    setRecording(false);
    if (state.mr && state.mr.state !== "inactive") state.mr.stop();
  }

  const canSend = !busy && !recording && (text.trim() || audio || leaf || bottle);

  function send() {
    if (!canSend) {
      if (!busy) onNotice({
        en: "Please record a voice note, type a message or add a photo.",
        ur: "آواز کا پیغام ریکارڈ کریں، لکھ کر بھیجیں یا تصویر لگائیں۔",
      });
      return;
    }
    onSend({ text, audio, leaf, bottle });
  }

  return (
    <section className="card chat">
      <h2 className="card-title">
        <span className="ur">اپنا سوال بھیجیں</span> <small>Ask Zarkhez</small>
      </h2>

      <div className="mic-row">
        <button
          type="button"
          className={recording ? "mic on" : "mic"}
          disabled={busy}
          onPointerDown={startRec}
          onPointerUp={stopRec}
          onPointerLeave={recording ? stopRec : undefined}
          onPointerCancel={stopRec}
          onContextMenu={(e) => e.preventDefault()}
          aria-label="Hold to record a voice note"
        >
          <span className="mic-icon" aria-hidden="true">🎤</span>
          <span className="mic-text">
            {recording ? (
              <>
                <span className="ur">بول رہے ہیں… چھوڑیں تو رک جائے گا</span>
                <small>Recording {(elapsed / 1000).toFixed(1)} s · release to stop</small>
              </>
            ) : (
              <>
                <span className="ur">دبا کر رکھیں اور بولیں</span>
                <small>Hold to record</small>
              </>
            )}
          </span>
        </button>
      </div>

      {audio && !recording && (
        <div className="voice-clip">
          <audio controls src={audio.url} />
          <button type="button" className="link-btn" onClick={() => setAudio(null)}>
            <span className="ur">ہٹائیں</span> Remove
          </button>
        </div>
      )}

      <div className="photos">
        <PhotoInput id="leaf-input" ur="پتے کی تصویر" en="Leaf photo" file={leaf} onFile={setLeaf} />
        <PhotoInput id="bottle-input" ur="بوتل کی تصویر" en="Bottle photo" file={bottle} onFile={setBottle} />
      </div>

      <textarea
        className="text-in"
        dir="auto"
        rows={2}
        maxLength={2000}
        placeholder="یہاں لکھیں… / Type here (Urdu, Roman Urdu or English)"
        value={text}
        onChange={(e) => setText(e.target.value)}
      />

      <div className="row-between">
        <button type="button" className="ghost-btn" onClick={onLocate} disabled={locating || busy}>
          📍 {locating ? "…" : gps ? <span className="ur">لوکیشن مل گئی</span> : <span className="ur">میری لوکیشن</span>}
          <small>{gps ? "Location on" : "Use my location"}</small>
        </button>
        <button type="button" className="send-btn" onClick={send} disabled={!canSend}>
          {busy ? <span className="ur">انتظار کریں…</span> : <span className="ur">بھیجیں</span>}
          <small>{busy ? "Working" : "Send"}</small>
        </button>
      </div>
    </section>
  );
}
