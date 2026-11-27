"""Evaluate the leaf disease model on data/eval (CLAUDE.md section 7).

Manifest: data/eval/manifest.csv with columns
    path,crop,true_label,source_url,licence
- path: relative to data/eval/ (e.g. images/internet/wheat_yellow_rust/001.jpg)
- crop: the farmer's crop to simulate, 'wheat' or 'rice' (for "not a leaf /
  other crop" images, put the crop the farmer would have selected)
- true_label: a model label (Wheat___Healthy, Wheat___Yellow_Rust,
  Wheat___Brown_Rust, Rice___Healthy, Rice___Brown_Spot, Rice___Leaf_Blast)
  or 'Invalid' (not a leaf) or 'other_crop' (a leaf of another plant)
- source_url: page the image came from, or 'own' for our own phone photos
- licence: e.g. CC BY 4.0, CC0, Public domain, own

Group: a row is 'own' if source_url is 'own' or the path contains '/own/';
otherwise 'internet'. The two groups are reported separately because public
images may overlap the model's training data.

What the script compares (each image is run through the model only twice per
crop mode: original and horizontally flipped; variants are built from those):
- crop mode: full image vs centre square crop
- TTA: original only vs average(original, flip)
- scoring: 'plain' = top label over all 13 classes;
           'crop' = if top is Invalid -> reject, else the best label among the
                    farmer's crop classes (renormalised);
           'gate' = what the app does: if top is Invalid or on another crop ->
                    no answer (retake / not sure), else the in-crop label.
                    Its threshold table shows precision of confident answers
                    (accuracy on covered) and how often we answer (coverage).

Scoring space: the 6 wheat/rice labels + REJECT. Invalid and corn/potato
predictions count as REJECT; 'Invalid' and 'other_crop' truths expect REJECT.

Run:  python -m backend.scripts.eval_disease [--manifest ...] [--out ...]
"""

from __future__ import annotations

import argparse
import csv
import sys
import time
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from backend import config
from backend.tools import disease

EVAL_DIR = config.ROOT_DIR / "data" / "eval"
# Photo sources never used to fine-tune the model (see fetch_train_images.py).
HELDOUT_SOURCES = ("iari", "rl06b", "rl06h")
TARGET_LABELS = [
    "Wheat___Healthy",
    "Wheat___Yellow_Rust",
    "Wheat___Brown_Rust",
    "Rice___Healthy",
    "Rice___Brown_Spot",
    "Rice___Leaf_Blast",
]
REJECT = "REJECT"
CLASSES = TARGET_LABELS + [REJECT]
THRESHOLDS = [0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
SHORT = {
    "Wheat___Healthy": "W-healthy",
    "Wheat___Yellow_Rust": "W-yellow",
    "Wheat___Brown_Rust": "W-brown",
    "Rice___Healthy": "R-healthy",
    "Rice___Brown_Spot": "R-brownspot",
    "Rice___Leaf_Blast": "R-blast",
    REJECT: "REJECT",
}


@dataclass
class Row:
    path: str
    crop: str
    true_label: str
    source_url: str
    licence: str

    @property
    def group(self) -> str:
        own = self.source_url.strip().lower() == "own" or "/own/" in self.path.replace("\\", "/").lower()
        return "own" if own else "internet"

    @property
    def truth(self) -> str:
        return self.true_label if self.true_label in TARGET_LABELS else REJECT

    @property
    def true_crop(self) -> str:
        return disease.parse_label(self.true_label)[0] if self.true_label in TARGET_LABELS else "none"


@dataclass
class Outcome:
    row: Row
    pred: str  # one of CLASSES
    conf: float
    top_label: str
    top_crop: str


@dataclass
class Variant:
    name: str
    crop_mode: str
    tta: bool
    scoring: str  # plain | crop
    outcomes: list[Outcome] = field(default_factory=list)


def read_manifest(path: Path) -> tuple[list[Row], list[str]]:
    """Read and validate the manifest. Returns (good rows, problems)."""
    rows, problems = [], []
    if not path.exists():
        return rows, [f"manifest not found: {path}"]
    with path.open(newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        need = {"path", "crop", "true_label", "source_url", "licence"}
        if not need.issubset(reader.fieldnames or []):
            return rows, [f"manifest columns must be {sorted(need)}, got {reader.fieldnames}"]
        for i, rec in enumerate(reader, start=2):
            row = Row(**{k: (rec.get(k) or "").strip() for k in need})
            if not row.path:
                continue
            if row.crop not in ("wheat", "rice"):
                problems.append(f"line {i}: crop must be wheat or rice ({row.path})")
                continue
            if row.true_label not in TARGET_LABELS + ["Invalid", "other_crop"]:
                problems.append(f"line {i}: unknown true_label '{row.true_label}' ({row.path})")
                continue
            if not row.licence:
                problems.append(f"line {i}: missing licence ({row.path})")
                continue
            if not (EVAL_DIR / row.path).exists():
                problems.append(f"line {i}: file not found ({row.path})")
                continue
            rows.append(row)
    return rows, problems


def source_of(row: Row) -> str:
    """Short source name: 'own', or the file-name prefix written by fetch_eval_images (jic, bd5...)."""
    if row.group == "own":
        return "own"
    name = Path(row.path).name
    return name.split("_", 1)[0] if "_" in name else "other"


def in_group(row: Row, group: str) -> bool:
    """'all', 'own', 'internet', or 'unseen' (internet photos from HELDOUT_SOURCES)."""
    if group == "all":
        return True
    if group == "unseen":
        return row.group == "internet" and source_of(row) in HELDOUT_SOURCES
    return row.group == group


def to_class(label: str) -> str:
    """Map any model label to the scoring space (6 targets + REJECT)."""
    return label if label in TARGET_LABELS else REJECT


def score_variant(variant: Variant, row: Row, scores: dict[str, float]) -> Outcome:
    """Turn one softmax into a scored outcome for this variant."""
    pred = disease.build_prediction(scores, row.crop, tta=variant.tta, crop_mode=variant.crop_mode)
    if variant.scoring == "gate":
        # Same rule as leaf.decide_leaf (model part only): Invalid or a top label
        # on another crop -> no answer (retake / not sure). Confidence 0 means
        # "never counted as a confident answer" in the threshold table.
        if pred.top_label == disease.INVALID_LABEL or pred.crop_of_top != row.crop:
            return Outcome(row=row, pred=REJECT, conf=0.0, top_label=pred.top_label, top_crop=pred.crop_of_top)
        return Outcome(row=row, pred=to_class(pred.in_crop_label), conf=pred.in_crop_score, top_label=pred.top_label, top_crop=pred.crop_of_top)
    if variant.scoring == "crop" and pred.top_label != disease.INVALID_LABEL:
        label, conf = pred.in_crop_label, pred.in_crop_score
    else:
        label, conf = pred.top_label, pred.top_score
    return Outcome(row=row, pred=to_class(label), conf=conf, top_label=pred.top_label, top_crop=pred.crop_of_top)


# ------------------------------------------------------------------ metrics


def metrics(outcomes: list[Outcome]) -> dict:
    """Accuracy, per-class P/R, confusion, crop confusion, threshold table."""
    n = len(outcomes)
    if n == 0:
        return {"n": 0}
    correct = sum(o.pred == o.row.truth for o in outcomes)
    confusion = {t: Counter() for t in CLASSES}
    for o in outcomes:
        confusion[o.row.truth][o.pred] += 1
    per_class = {}
    for c in CLASSES:
        tp = confusion[c][c]
        support = sum(confusion[c].values())
        predicted = sum(confusion[t][c] for t in CLASSES)
        per_class[c] = {
            "support": support,
            "precision": tp / predicted if predicted else None,
            "recall": tp / support if support else None,
        }
    leafs = [o for o in outcomes if o.row.truth != REJECT]
    crop_conf = sum(o.top_crop != o.row.true_crop for o in leafs) / len(leafs) if leafs else None
    thresholds = []
    for t in THRESHOLDS:
        covered = [o for o in outcomes if o.conf >= t]
        acc = sum(o.pred == o.row.truth for o in covered) / len(covered) if covered else None
        thresholds.append({"t": t, "coverage": len(covered) / n, "accuracy": acc, "n": len(covered)})
    return {
        "n": n,
        "accuracy": correct / n,
        "macro_recall": _mean([v["recall"] for v in per_class.values() if v["recall"] is not None]),
        "confusion": confusion,
        "per_class": per_class,
        "crop_confusion": crop_conf,
        "thresholds": thresholds,
    }


def _mean(values):
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def pct(x) -> str:
    return "n/a" if x is None else f"{100 * x:.1f}%"


# ------------------------------------------------------------------ report


def detail_section(title: str, m: dict) -> list[str]:
    """Markdown for one variant + group."""
    if m["n"] == 0:
        return [f"#### {title}", "", "No images in this group.", ""]
    lines = [f"#### {title}", "", f"Images: {m['n']} | accuracy {pct(m['accuracy'])} | macro recall {pct(m['macro_recall'])} | crop confusion (model's top label on the wrong crop) {pct(m['crop_confusion'])}", ""]
    lines += ["| class | support | precision | recall |", "|---|---|---|---|"]
    for c in CLASSES:
        v = m["per_class"][c]
        lines.append(f"| {SHORT[c]} | {v['support']} | {pct(v['precision'])} | {pct(v['recall'])} |")
    lines += ["", "Confusion matrix (rows = truth, columns = prediction):", ""]
    lines.append("| truth \\ pred | " + " | ".join(SHORT[c] for c in CLASSES) + " |")
    lines.append("|---" * (len(CLASSES) + 1) + "|")
    for t in CLASSES:
        lines.append(f"| {SHORT[t]} | " + " | ".join(str(m["confusion"][t][p]) for p in CLASSES) + " |")
    lines += ["", "| threshold | coverage | accuracy on covered | images covered |", "|---|---|---|---|"]
    for r in m["thresholds"]:
        lines.append(f"| {r['t']:.1f} | {pct(r['coverage'])} | {pct(r['accuracy'])} | {r['n']} |")
    return lines + [""]


def write_report(variants: list[Variant], rows: list[Row], problems: list[str], out: Path, seconds: float) -> str:
    groups = ["internet", "unseen", "own", "all"]
    counts = Counter((r.group, SHORT[r.truth]) for r in rows)
    lines = [
        "# Disease model evaluation",
        "",
        f"Model: `{config.DISEASE_MODEL_DIR.name}` | images: {len(rows)} | run time {seconds:.0f} s",
        "",
        f"Group **unseen** = internet photos from sources never used for fine-tuning ({', '.join(HELDOUT_SOURCES)}).",
        "",
        "Public (internet) images may overlap the model's training data, so trust the **own** numbers more.",
        "",
        "## Images per class",
        "",
        "| class | internet | own |",
        "|---|---|---|",
    ]
    for c in CLASSES:
        lines.append(f"| {SHORT[c]} | {counts[('internet', SHORT[c])]} | {counts[('own', SHORT[c])]} |")
    if problems:
        lines += ["", "## Manifest problems (rows skipped)", ""] + [f"- {p}" for p in problems]

    lines += ["", "## Variant comparison", "", "Accuracy over the 6 wheat/rice classes + REJECT. 'acc@0.6' = accuracy on images whose confidence is at least 0.6, and 'cov@0.6' = share of images that pass.", ""]
    lines.append("| variant | group | n | accuracy | macro recall | crop confusion | acc@0.6 | cov@0.6 |")
    lines.append("|---|---|---|---|---|---|---|---|")
    results = {}
    for v in variants:
        for g in groups:
            outs = [o for o in v.outcomes if in_group(o.row, g)]
            m = metrics(outs)
            results[(v.name, g)] = m
            if m["n"] == 0:
                continue
            t06 = next(r for r in m["thresholds"] if r["t"] == 0.6)
            lines.append(
                f"| {v.name} | {g} | {m['n']} | {pct(m['accuracy'])} | {pct(m['macro_recall'])} | {pct(m['crop_confusion'])} | {pct(t06['accuracy'])} | {pct(t06['coverage'])} |"
            )

    # Accuracy per source dataset and class: shows which kinds of photo fail.
    lines += ["", "## Accuracy per source dataset (correct / images)", ""]
    lines.append("| class | source | " + " | ".join(v.name for v in variants) + " |")
    lines.append("|---" * (len(variants) + 2) + "|")
    keys = sorted({(o.row.truth, source_of(o.row)) for o in variants[0].outcomes})
    for truth, src in keys:
        cells = []
        for v in variants:
            outs = [o for o in v.outcomes if o.row.truth == truth and source_of(o.row) == src]
            cells.append(f"{sum(o.pred == truth for o in outs)}/{len(outs)}")
        lines.append(f"| {SHORT[truth]} | {src} | " + " | ".join(cells) + " |")

    lines += ["", "## Details per variant", ""]
    for v in variants:
        lines += [f"### {v.name}", ""]
        for g in groups:
            lines += detail_section(f"{v.name}: {g}", results[(v.name, g)])

    lines += ["## Mistakes (first variant, for manual review)", "", "| path | truth | predicted | confidence | model top label |", "|---|---|---|---|---|"]
    for o in variants[0].outcomes:
        if o.pred != o.row.truth:
            lines.append(f"| {o.row.path} | {SHORT[o.row.truth]} | {SHORT[o.pred]} | {o.conf:.2f} | {o.top_label} |")
    text = "\n".join(lines) + "\n"
    out.write_text(text, encoding="utf-8")
    return text


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--manifest", type=Path, default=EVAL_DIR / "manifest.csv")
    parser.add_argument("--out", type=Path, default=EVAL_DIR / "report.md")
    parser.add_argument("--predictions", type=Path, default=EVAL_DIR / "predictions.csv")
    parser.add_argument("--model-dir", type=Path, default=None, help="evaluate another model folder (e.g. the fine-tuned one)")
    args = parser.parse_args()
    if args.model_dir:
        config.DISEASE_MODEL_DIR = args.model_dir.resolve()
    print(f"Model: {config.DISEASE_MODEL_DIR}")

    rows, problems = read_manifest(args.manifest)
    for p in problems:
        print("SKIP", p)
    if not rows:
        print("No usable images in the manifest. Add images and rows to data/eval/manifest.csv first.")
        return 1

    start = time.time()
    variants = [
        Variant(f"{mode}/{'tta' if tta else 'no-tta'}/{scoring}", mode, tta, scoring)
        for mode in ("full", "center")
        for tta in (False, True)
        for scoring in ("plain", "crop", "gate")
    ]
    pred_rows = []
    for i, row in enumerate(rows, 1):
        for mode in ("full", "center"):
            try:
                img = disease.load_image(EVAL_DIR / row.path, mode)
                orig, flip = disease.softmax_scores([img, disease.ImageOps.mirror(img)])
            except Exception as exc:  # noqa: BLE001
                print(f"ERROR {row.path}: {exc}")
                orig = flip = None
            for v in variants:
                if v.crop_mode != mode:
                    continue
                if orig is None:
                    v.outcomes.append(Outcome(row, REJECT, 0.0, "error", "none"))
                    continue
                scores = {k: (orig[k] + flip[k]) / 2 for k in orig} if v.tta else orig
                o = score_variant(v, row, scores)
                v.outcomes.append(o)
                pred_rows.append([row.path, row.group, row.truth, v.name, o.pred, f"{o.conf:.4f}", o.top_label])
        if i % 10 == 0 or i == len(rows):
            print(f"  {i}/{len(rows)} images done")

    with args.predictions.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["path", "group", "truth", "variant", "pred", "conf", "top_label"])
        w.writerows(pred_rows)

    text = write_report(variants, rows, problems, args.out, time.time() - start)
    start_cmp = text.index("## Variant comparison")
    print(text[start_cmp : text.index("## Details per variant")])
    print(f"Report written to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
