import { PRODUCT_TYPE, SPRAY_VERDICT } from "../labels.js";

function windowText(sw) {
  if (!sw || !sw.start) return null;
  const [d, t] = sw.start.split("T");
  const [y, m, day] = d.split("-").map(Number);
  const date = new Date(Date.UTC(y, m - 1, day));
  const label = date.toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short", timeZone: "UTC" });
  return `${label}, ${t}`;
}

/** Spray result: bottle read from the label, match vs the leaf problem, safe spray time. */
export default function SprayCard({ spray, bottle, water }) {
  const sw = water && water.spray_window;
  if (!spray && !bottle && !sw) return null;
  const v = spray && (SPRAY_VERDICT[spray.verdict] || { ur: "", en: spray.verdict, tone: "warn" });
  const pt = bottle && PRODUCT_TYPE[bottle.product_type];
  const when = windowText(sw);

  return (
    <section className="card spray">
      <h2 className="card-title">
        <span className="ur">سپرے</span> <small>Spray</small>
      </h2>

      {v && (
        <>
          <div className={`chip big tone-${v.tone}`}>
            <span className="ur">{v.ur}</span> <small>{v.en}</small>
          </div>
          <p className="small">{spray.reason_en}</p>
        </>
      )}

      {bottle && (
        <div className="kv">
          <div>
            <span>Bottle</span>
            <b>{bottle.label_readable ? bottle.product_name || "—" : "Label not readable"}</b>
          </div>
          {pt && (
            <div>
              <span>Type</span>
              <b>
                <span className="ur">{pt.ur}</span> · {pt.en}
              </b>
            </div>
          )}
          {spray && spray.needed_type && (
            <div>
              <span>Needed</span>
              <b>
                <span className="ur">{PRODUCT_TYPE[spray.needed_type]?.ur}</span> · {PRODUCT_TYPE[spray.needed_type]?.en || spray.needed_type}
              </b>
            </div>
          )}
        </div>
      )}

      {sw && (
        <div className={sw.ok ? "window ok" : "window no"}>
          <div>
            🕒 <span className="ur">سپرے کا محفوظ وقت</span> <small>Safe spray time</small>
          </div>
          <b>{sw.ok && when ? when : "No safe time in the next 3 days"}</b>
          <small className="muted">{sw.reason_en}</small>
        </div>
      )}

      {(spray?.officer_line || spray?.verdict === "match" || spray?.verdict === "wrong_type") && (
        <p className="officer">
          <span className="ur">لیبل پر لکھی ہدایات پڑھیں اور زرعی افسر سے تصدیق کریں۔</span>
          <small>Follow the label and confirm with your agriculture officer.</small>
        </p>
      )}
    </section>
  );
}
