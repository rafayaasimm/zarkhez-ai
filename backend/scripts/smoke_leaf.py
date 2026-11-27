"""Smoke test: the full leaf check on one real photo (1 Gemini call).

    python -m backend.scripts.smoke_leaf <image> <wheat|rice>
"""

from __future__ import annotations

import sys
import time

from backend.tools import disease, leaf


def main() -> int:
    path, crop = sys.argv[1], sys.argv[2]
    t = time.time()
    pred = disease.predict(path, crop)
    print(f"model   : top={pred.top_label} {pred.top_score:.3f} | in-crop={pred.in_crop_label} {pred.in_crop_score:.3f}")
    meas = leaf.measure(path, "smoke_leaf")
    print(f"measure : lesion={meas.lesion_pct}% marked={meas.marked_image_path} error={meas.error}")
    check = leaf.gemini_check(path, crop, leaf.candidate_labels_for(crop))
    print(f"gemini  : {check.model_dump()}")
    res = leaf.decide_leaf(pred, check, crop, lesion_pct=meas.lesion_pct)
    print(f"decision: {res.model_dump()}")
    print(f"time    : {time.time() - t:.1f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
