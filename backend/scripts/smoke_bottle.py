"""Smoke test: read real bottle photos with Gemini (1 call per photo) and run the spray check.

    python -m backend.scripts.smoke_bottle [image ...]

Default: the 3 real fungicide photos supplied by the user (data/samples/bottles/
bottle_fungicide_01..03.jpg). Each bottle is checked against a fungal disease
(wheat rust / rice blast case) and against an insect pest (wrong-type case).
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

from backend import config
from backend.tools import bottle, spray

DEFAULT = [config.ROOT_DIR / "data" / "samples" / "bottles" / f"bottle_fungicide_0{i}.jpg" for i in (1, 2, 3)]


def main() -> int:
    paths = [Path(p) for p in sys.argv[1:]] or DEFAULT
    print(f"Gemini model: {config.GEMINI_MODEL}")
    for path in paths:
        t = time.time()
        info = bottle.read_bottle(path)
        print(f"\n=== {path.name}  ({time.time() - t:.1f} s)")
        for key, val in info.model_dump().items():
            print(f"  {key:18}: {val}")
        for cat in ("fungal_disease", "insect_pest"):
            r = spray.check_spray(cat, info.product_type)
            print(f"  spray vs {cat:15}: {r.verdict:11} | {r.reason_en}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
