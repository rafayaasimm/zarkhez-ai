"""Smoke test: understand the 3 real voice notes with Gemini (1 call per note).

    python -m backend.scripts.smoke_listen [audio ...]

Default: data/samples/voice/voice_01..03 (user-recorded WhatsApp notes, .m4a).
The crop hint is taken from the file name (wheat / rice), like the crop picked
on the screen. No photos are passed, so the intent comes only from the voice.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

from backend import config
from backend.tools import listen

DEFAULT = sorted((config.ROOT_DIR / "data" / "samples" / "voice").glob("voice_0*.m4a"))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    paths = [Path(p) for p in sys.argv[1:]] or DEFAULT
    print(f"Gemini model: {config.GEMINI_MODEL}")
    for path in paths:
        hint = "rice" if "rice" in path.name else "wheat" if "wheat" in path.name else None
        t = time.time()
        req = listen.understand(path, None, hint)
        print(f"\n=== {path.name}  (crop hint {hint}, {time.time() - t:.1f} s)")
        for key, val in req.model_dump().items():
            print(f"  {key:16}: {val}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
