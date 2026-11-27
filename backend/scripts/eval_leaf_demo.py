"""Run the whole leaf check on the 22 demo photos (data/samples/demo) and report accuracy.

    python -m backend.scripts.eval_leaf_demo

Reuses Gemini answers already saved in data/eval/leaf_checks.jsonl for the
same photo (demo files are copies of data/eval photos, some renamed without
brackets); calls Gemini only for photos with no saved answer, and saves those.
Writes data/samples/demo/leaf_demo_report.md and leaf_demo_results.csv.

NOTE: the demo photos were picked (2026-11-27) partly because the model got
them right, so these numbers are a demo check, not a fair accuracy estimate.
"""

from __future__ import annotations

import csv
import json
import sys
import time
from collections import Counter
from pathlib import Path

from backend import config
from backend.schemas import LeafCheck
from backend.scripts.eval_leaf import CACHE, gemini_answer, load_cache
from backend.tools import disease, leaf

DEMO = config.ROOT_DIR / "data" / "samples" / "demo"
TARGETS = ["Wheat___Healthy", "Wheat___Yellow_Rust", "Wheat___Brown_Rust",
           "Rice___Healthy", "Rice___Brown_Spot", "Rice___Leaf_Blast"]


def norm(name: str) -> str:
    """File name without brackets, for matching demo copies to eval photos."""
    return name.replace("(", "").replace(")", "").lower()


def expected(row: dict) -> str:
    """What the app should do: the label (confident/healthy), 'retake' or 'not_sure'."""
    folder = row["file"].split("/")[0]
    if folder.startswith("retake"):
        return "retake"
    if folder == "not_sure":
        return "not_sure"
    return row["true_label"]


def main() -> int:
    rows = list(csv.DictReader((DEMO / "demo_manifest.csv").open(encoding="utf-8-sig")))
    cache = load_cache()
    by_name = {}
    for key, rec in cache.items():
        path, crop, model = key.split("|")
        if model == config.GEMINI_MODEL and not rec["check"].get("error"):
            by_name[(norm(Path(path).name), crop)] = rec
    labels = disease.model_labels()
    out, calls, reused = [], 0, 0
    t0 = time.time()
    with CACHE.open("a", encoding="utf-8") as fh:
        for row in rows:
            path, crop = DEMO / row["file"], row["farmer_crop"]
            key = f"demo/{row['file']}|{crop}|{config.GEMINI_MODEL}"
            rec = cache.get(key) or by_name.get((norm(path.name), crop))
            if rec and not rec["check"].get("error"):
                reused += 1
            else:
                if calls:
                    time.sleep(1.0)
                check = leaf.gemini_check(path, crop, leaf.candidate_labels_for(crop, labels))
                calls += 1
                rec = {"key": key, "check": check.model_dump()}
                if not check.error:
                    fh.write(json.dumps(rec) + "\n")
                    fh.flush()
            check = LeafCheck(**rec["check"])
            pred = disease.predict(path, crop)
            meas = leaf.measure(path, "demo_" + path.stem)
            res = leaf.decide_leaf(pred, check, crop, lesion_pct=meas.lesion_pct)
            got = res.label if res.verdict in ("confident", "healthy") else res.verdict
            exp = expected(row)
            out.append({
                "file": row["file"], "crop": crop, "expected": exp, "got": got, "verdict": res.verdict,
                "ok": got == exp, "model_in_crop": pred.in_crop_label, "model_score": round(pred.in_crop_score, 3),
                "gemini": "ERROR" if check.error else check.chosen_label,
                "gemini_ok": (not check.error) and gemini_answer(check, crop) == (exp if exp in TARGETS else "REJECT"),
                "lesion_pct": meas.lesion_pct, "reason": res.reason_en,
            })
            print(f"{'OK ' if got == exp else 'XX '} {row['file']:<75} expected={exp:<20} got={got:<20} "
                  f"gemini={out[-1]['gemini']:<20} lesion={meas.lesion_pct}%")

    with (DEMO / "leaf_demo_results.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    md = report(out, calls, reused, time.time() - t0)
    (DEMO / "leaf_demo_report.md").write_text(md, encoding="utf-8")
    print("\n" + md)
    return 0


def report(out, calls, reused, secs) -> str:
    n = len(out)
    ok = sum(r["ok"] for r in out)
    answered = [r for r in out if r["verdict"] in ("confident", "healthy")]
    v = Counter(r["verdict"] for r in out)
    L = [f"# Leaf check on the demo photos ({time.strftime('%Y-%m-%d')})", "",
         f"DEMO DATA ONLY: {n} public CC BY 4.0 photos in data/samples/demo. Gemini `{config.GEMINI_MODEL}` "
         f"(saved answers reused: {reused}, new calls: {calls}), model `{config.DISEASE_MODEL_DIR.name}`, "
         f"threshold {config.DISEASE_CONFIDENCE_THRESHOLD}. {secs:.0f} s.", "",
         "These photos were picked partly because the model alone got them right, so this is a demo check, "
         "not a fair accuracy number (see data/eval/report.md for that).", "",
         "| | result |", "|---|---|",
         f"| **App gives the expected outcome** (right label, or retake / not_sure where expected) | **{ok} of {n} ({100 * ok / n:.0f}%)** |",
         f"| Confident/healthy answers that are right | {sum(r['ok'] for r in answered)} of {len(answered)} |",
         f"| Gemini alone right | {sum(r['gemini_ok'] for r in out)} of {n} |",
         f"| Model alone in-crop label right (leaf photos) | {sum(r['model_in_crop'] == r['expected'] for r in out if r['expected'] in TARGETS)} of "
         f"{sum(r['expected'] in TARGETS for r in out)} |",
         f"| Verdicts | confident {v['confident']}, healthy {v['healthy']}, not_sure {v['not_sure']}, retake {v['retake']} |",
         "", "## Photos that did not give the expected outcome", ""]
    bad = [r for r in out if not r["ok"]]
    L += [f"- `{r['file']}`: expected {r['expected']}, got {r['got']} ({r['reason']})" for r in bad] or ["None."]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    sys.exit(main())
