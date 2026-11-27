"""Evaluate the whole leaf check (model + OpenCV + Gemini + decide_leaf) on data/eval.

    python -m backend.scripts.eval_leaf --per-class 4 --negatives 6     # sample (default)
    python -m backend.scripts.eval_leaf --all                           # every image

Gemini costs quota, so by default only a stratified random sample is run
(fixed seed). Gemini answers are cached in data/eval/leaf_checks.jsonl, so a
re-run (or a bigger sample later) only calls Gemini for new photos.

Reports, written into data/eval/report.md between leaf-eval markers:
- Gemini alone: its multiple-choice answer vs the true label.
- Model alone (app gate rule, threshold from config) on the same photos.
- Combined decision: verdict counts, accuracy of confident/healthy answers,
  not_sure rate, and how many reject photos were (correctly) not answered.
Gemini failures (503/504/429/timeout) are counted and shown, never hidden.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image

from backend import config
from backend.schemas import LeafCheck
from backend.scripts.eval_disease import (
    EVAL_DIR, HELDOUT_SOURCES, REJECT, SHORT, TARGET_LABELS, Row, read_manifest, source_of,
)
from backend.tools import disease, leaf

CACHE = EVAL_DIR / "leaf_checks.jsonl"
START, END = "<!-- leaf-eval start -->", "<!-- leaf-eval end -->"
ANSWERED = ("confident", "healthy")


def sample_rows(rows: list[Row], per_class: int, negatives: int, seed: int) -> list[Row]:
    """Stratified sample: per_class photos of each wheat/rice class + some reject photos."""
    rng = random.Random(seed)
    by_class = defaultdict(list)
    for r in rows:
        by_class[r.truth].append(r)
    out = []
    for lab in TARGET_LABELS:
        pool = by_class.get(lab, [])
        out += rng.sample(pool, min(per_class, len(pool)))
    neg = by_class.get(REJECT, [])
    out += rng.sample(neg, min(negatives, len(neg)))
    return out


def load_cache() -> dict[str, dict]:
    if not CACHE.exists():
        return {}
    out = {}
    for line in CACHE.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rec = json.loads(line)
            out[rec["key"]] = rec
    return out


def gemini_answer(check: LeafCheck, crop: str) -> str:
    """Gemini's answer in the scoring space: one of the 6 labels, or REJECT."""
    if not check.is_leaf or not check.photo_ok or check.chosen_label == leaf.NONE_LABEL:
        return REJECT
    if check.crop_seen not in (crop, "unknown"):
        return REJECT
    return check.chosen_label


def model_gate(pred, crop: str, threshold: float) -> str:
    """Model alone with the Phase 1 app rule: Invalid / other crop / low score -> REJECT (not answered)."""
    if pred.top_label == disease.INVALID_LABEL or pred.crop_of_top != crop or pred.in_crop_score < threshold:
        return REJECT
    return pred.in_crop_label


def pct(a: int, b: int) -> str:
    return f"{100 * a / b:.1f}%" if b else "n/a"


def make_side_by_side(original: Path, marked: Path, out: Path, caption_h: int = 0) -> None:
    """Original (left) and marked (right) at the same 600 px width."""
    m = Image.open(marked).convert("RGB")
    o = Image.open(original).convert("RGB").resize(m.size)
    sheet = Image.new("RGB", (m.width * 2 + 10, m.height), "white")
    sheet.paste(o, (0, 0))
    sheet.paste(m, (m.width + 10, 0))
    sheet.save(out, quality=88)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--per-class", type=int, default=4)
    ap.add_argument("--negatives", type=int, default=6)
    ap.add_argument("--all", action="store_true", help="every image in the manifest")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--pause", type=float, default=1.0, help="seconds between Gemini calls")
    ap.add_argument("--no-report", action="store_true")
    ap.add_argument("--cached-only", action="store_true",
                    help="never call Gemini; photos without a cached answer get a flagged 'not run' fallback")
    args = ap.parse_args()

    rows, problems = read_manifest(EVAL_DIR / "manifest.csv")
    for p in problems:
        print("manifest problem:", p)
    picked = rows if args.all else sample_rows(rows, args.per_class, args.negatives, args.seed)
    threshold = config.DISEASE_CONFIDENCE_THRESHOLD
    cache = load_cache()
    labels = disease.model_labels()
    t0 = time.time()
    results, calls = [], 0

    with CACHE.open("a", encoding="utf-8") as cache_fh:
        for i, row in enumerate(picked, 1):
            path = EVAL_DIR / row.path
            pred = disease.predict(path, row.crop)
            run_id = "eval_" + Path(row.path).stem.replace(" ", "_").replace("(", "").replace(")", "")
            meas = leaf.measure(path, run_id)
            key = f"{row.path}|{row.crop}|{config.GEMINI_MODEL}"
            rec = cache.get(key)
            if args.cached_only and (rec is None or rec["check"].get("error")):
                rec = {"key": key, "check": LeafCheck(error="Gemini not run (--cached-only)").model_dump()}
            elif rec is None or rec["check"].get("error"):
                if calls:
                    time.sleep(args.pause)
                check = leaf.gemini_check(path, row.crop, leaf.candidate_labels_for(row.crop, labels))
                calls += 1
                rec = {"key": key, "check": check.model_dump()}
                if not check.error:
                    cache_fh.write(json.dumps(rec) + "\n")
                    cache_fh.flush()
            check = LeafCheck(**rec["check"])
            res = leaf.decide_leaf(pred, check, row.crop, lesion_pct=meas.lesion_pct, threshold=threshold)
            results.append((row, pred, check, meas, res))
            g = "ERR" if check.error else SHORT.get(gemini_answer(check, row.crop), "?")
            print(f"[{i:>3}/{len(picked)}] {SHORT[row.truth]:<12} model={SHORT.get(model_gate(pred, row.crop, threshold), '?'):<12} "
                  f"gemini={g:<12} -> {res.verdict:<9} lesion={meas.lesion_pct}%  {row.path}")
    secs = time.time() - t0

    md = build_report(results, threshold, len(rows), args, calls, secs)
    print()
    print(md)
    if not args.no_report:
        write_section(EVAL_DIR / "report.md", md)
        print(f"\nwritten to {EVAL_DIR / 'report.md'}")

    # side-by-side examples of the marking (first sick photos of 3 different classes)
    ex_dir = config.ROOT_DIR / "files" / "leaf_examples"
    ex_dir.mkdir(parents=True, exist_ok=True)
    seen = set()
    for row, pred, check, meas, res in results:
        if row.truth in ("Wheat___Yellow_Rust", "Wheat___Brown_Rust", "Rice___Brown_Spot", "Rice___Leaf_Blast") \
                and row.truth not in seen and meas.marked_image_path and len(seen) < 3:
            seen.add(row.truth)
            out = ex_dir / f"{SHORT[row.truth]}_{Path(row.path).stem}_side_by_side.jpg"
            make_side_by_side(EVAL_DIR / row.path, Path(meas.marked_image_path), out)
            print(f"example: {out}  lesion={meas.lesion_pct}%  verdict={res.verdict}")
    return 0


def build_report(results, threshold, n_total, args, calls, secs) -> str:
    n = len(results)
    errors = sum(1 for _, _, c, _, _ in results if c.error)
    groups = {"sample": lambda r: True, "unseen": lambda r: source_of(r) in HELDOUT_SOURCES}
    L = [START, "", f"# Leaf check evaluation (Phase 2, {time.strftime('%Y-%m-%d')})", ""]
    what = "all photos" if args.all else (
        f"a stratified random SAMPLE of {n} of the {n_total} test photos "
        f"({args.per_class} per class + {args.negatives} reject photos, seed {args.seed})")
    L += [f"Run on {what}. Gemini model `{config.GEMINI_MODEL}`, disease model `{config.DISEASE_MODEL_DIR.name}`, "
          f"threshold {threshold}. New Gemini calls this run: {calls}; Gemini failures (after 1 retry): {errors}. "
          f"Run time {secs:.0f} s.", "",
          "Internet photos only (no own phone photos yet). Small sample: each % here moves a lot with one photo.", ""]

    L += ["## Summary", "", "| | " + " | ".join(f"{g} (n)" for g in groups) + " |", "|---|" + "---|" * len(groups)]

    def row_for(name, fn):
        cells = []
        for g, sel in groups.items():
            sub = [x for x in results if sel(x[0])]
            cells.append(fn(sub) + f" ({len(sub)})")
        L.append(f"| {name} | " + " | ".join(cells) + " |")

    def gem_acc(sub):
        ok = [x for x in sub if not x[2].error]
        return pct(sum(gemini_answer(c, r.crop) == r.truth for r, _, c, _, _ in ok), len(ok))

    def model_plain(sub):
        return pct(sum(p.in_crop_label == r.truth for r, p, _, _, _ in sub if r.truth != REJECT),
                   sum(1 for r, *_ in sub if r.truth != REJECT))

    def model_gate_prec(sub):
        ans = [(r, p) for r, p, *_ in sub if model_gate(p, r.crop, threshold) != REJECT]
        return f"{pct(sum(model_gate(p, r.crop, threshold) == r.truth for r, p in ans), len(ans))} right of {len(ans)} answered"

    def comb_prec(sub):
        ans = [(r, res) for r, _, _, _, res in sub if res.verdict in ANSWERED]
        return f"{pct(sum(res.label == r.truth for r, res in ans), len(ans))} right of {len(ans)} answered"

    def comb_cov(sub):
        return pct(sum(res.verdict in ANSWERED for *_, res in sub), len(sub))

    def rate(verdict):
        return lambda sub: pct(sum(res.verdict == verdict for *_, res in sub), len(sub))

    def rejects_held(sub):
        neg = [res for r, *_, res in sub if r.truth == REJECT]
        return f"{sum(res.verdict not in ANSWERED for res in neg)} of {len(neg)}"

    row_for("Gemini alone: accuracy (6 labels + reject)", gem_acc)
    row_for("Model alone: crop-restricted accuracy (leaf photos)", model_plain)
    row_for(f"Model alone, app gate t={threshold}: precision", model_gate_prec)
    row_for("**Combined: confident + healthy answers right**", comb_prec)
    row_for("Combined: share answered (confident or healthy)", comb_cov)
    row_for("Combined: not_sure rate", rate("not_sure"))
    row_for("Combined: retake rate", rate("retake"))
    row_for("Reject photos (soil, other crops) NOT answered", rejects_held)
    L.append("")

    L += ["## Per class (combined decision)", "",
          "| class | n | Gemini right | model in-crop right | confident | healthy | not_sure | retake | answered & right | mean lesion % |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for lab in TARGET_LABELS + [REJECT]:
        sub = [x for x in results if x[0].truth == lab]
        if not sub:
            continue
        v = Counter(res.verdict for *_, res in sub)
        g_ok = sum(gemini_answer(c, r.crop) == r.truth for r, _, c, _, _ in sub if not c.error)
        m_ok = "-" if lab == REJECT else str(sum(p.in_crop_label == lab for _, p, *_ in sub))
        right = sum(res.verdict in ANSWERED and res.label == lab for r, *_, res in sub)
        les = [m.lesion_pct for _, _, _, m, _ in sub if m.lesion_pct is not None]
        L.append(f"| {SHORT[lab]} | {len(sub)} | {g_ok} | {m_ok} | {v['confident']} | {v['healthy']} | {v['not_sure']} | "
                 f"{v['retake']} | {right} | {sum(les) / len(les):.1f} |")
    L.append("")

    wrong = [(r, c, res) for r, _, c, _, res in results
             if (res.verdict in ANSWERED and res.label != r.truth) or c.error]
    L += ["## Wrong confident answers and Gemini failures", ""]
    if not wrong:
        L.append("None in this sample.")
    for r, c, res in wrong:
        tag = f"Gemini error: {c.error}" if c.error else f"{res.verdict} {res.label} (truth {r.truth})"
        L.append(f"- `{r.path}`: {tag}")
    L += ["", "Disagreements between model and Gemini become not_sure by design (the farmer is told to ask the officer).",
          "lesion % = yellow/brown share of green+yellow/brown pixels (OpenCV colour rule, not a trained measure).", "", END]
    return "\n".join(L)


def write_section(report: Path, md: str) -> None:
    """Replace (or append) the leaf-eval section of report.md, keeping the Phase 1 text."""
    text = report.read_text(encoding="utf-8") if report.exists() else ""
    if START in text and END in text:
        before, rest = text.split(START, 1)
        after = rest.split(END, 1)[1]
        text = before + md + after
    else:
        text = md + "\n\n---\n\n" + text
    report.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
