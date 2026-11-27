import { LEAF_VERDICT, diseaseName } from "../labels.js";

/** Leaf result: marked photo, damage %, verdict and model score. */
export default function LeafCard({ leaf, markedUrl }) {
  if (!leaf) return null;
  const v = LEAF_VERDICT[leaf.verdict] || { ur: "", en: leaf.verdict, tone: "warn" };
  const name = diseaseName(leaf.label);
  const showName = leaf.verdict === "confident" || leaf.verdict === "healthy";
  return (
    <section className="card leaf">
      <h2 className="card-title">
        <span className="ur">پتے کی جانچ</span> <small>Leaf check</small>
      </h2>
      <div className="leaf-body">
        {markedUrl && (
          <a href={markedUrl} target="_blank" rel="noreferrer" className="leaf-img">
            <img src={markedUrl} alt="Leaf with damaged areas marked" loading="lazy" />
          </a>
        )}
        <div className="leaf-facts">
          <div className={`chip tone-${v.tone}`}>
            <span className="ur">{v.ur}</span> <small>{v.en}</small>
          </div>
          {showName && name.en && (
            <p className="leaf-name">
              {name.ur && <span className="ur">{name.ur}</span>} <small>{name.en}</small>
            </p>
          )}
          {leaf.verdict === "not_sure" && name.en && (
            <p className="muted small">Possible: {name.en} (not confirmed)</p>
          )}
          {leaf.lesion_pct != null && leaf.verdict !== "retake" && (
            <div className="meter" aria-label={`Damaged area ${leaf.lesion_pct} percent`}>
              <div className="meter-top">
                <span className="ur">متاثرہ حصہ</span>
                <b>{leaf.lesion_pct}%</b>
              </div>
              <div className="meter-bar">
                <span style={{ width: `${Math.min(100, leaf.lesion_pct)}%` }} />
              </div>
              <small>Damaged area (marked in the photo)</small>
            </div>
          )}
          {leaf.model_score != null && (
            <p className="muted small">Model score {leaf.model_score.toFixed(2)}</p>
          )}
          <p className="muted small">{leaf.reason_en}</p>
        </div>
      </div>
    </section>
  );
}
