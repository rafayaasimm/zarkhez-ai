"""Urdu voice reply with edge-tts (CLAUDE.md section 5.10).

speak(urdu, run_id) -> files/<run_id>/reply.mp3

Voice ur-PK-UzmaNeural first, tried twice (its NoAudioReceived errors come
and go); if both tries fail or time out, ur-PK-AsadNeural (the fallback).
A needed retry and the fallback are both flagged in warnings. Each try has
a 20 s timeout (section 8). edge-tts is free and needs no key, but it needs the
internet. On total failure: no mp3 (path None) and an error; the app then
shows the Urdu text only. Never raises.
"""

from __future__ import annotations

import asyncio
import re
import threading
from pathlib import Path
from typing import Optional

from backend import config
from backend.schemas import VoiceResult

VOICES = ["ur-PK-UzmaNeural", "ur-PK-AsadNeural"]
TIMEOUT_S = 20
FILES_DIR = config.ROOT_DIR / "files"
_SAFE_RUN_ID = re.compile(r"^[A-Za-z0-9_-]{1,80}$")


async def _save(text: str, voice: str, out: Path) -> None:
    import edge_tts

    await asyncio.wait_for(edge_tts.Communicate(text, voice).save(str(out)), timeout=TIMEOUT_S)


def _run(coro) -> None:
    """Run a coroutine from sync code, also when an event loop is already running (FastAPI, ADK)."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        asyncio.run(coro)
        return
    errors: list[BaseException] = []

    def target():
        try:
            asyncio.run(coro)
        except BaseException as exc:  # noqa: BLE001
            errors.append(exc)

    t = threading.Thread(target=target)
    t.start()
    t.join()
    if errors:
        raise errors[0]


def speak_detail(urdu: str, run_id: str, voices: Optional[list[str]] = None) -> VoiceResult:
    """Make the mp3 and say which voice was used. Never raises."""
    text = (urdu or "").strip()
    if not text:
        return VoiceResult(error="no text to speak")
    if not _SAFE_RUN_ID.match(run_id or ""):
        return VoiceResult(error=f"bad run_id {run_id!r} (letters, digits, _ and - only)")
    out_dir = FILES_DIR / run_id
    out = out_dir / "reply.mp3"
    warnings: list[str] = []
    errors: list[str] = []
    try:
        out_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        return VoiceResult(error=f"cannot make {out_dir}: {exc}")
    voices = voices or VOICES
    # The first voice gets one retry (its NoAudioReceived errors come and go), then the next voice.
    for i, voice in enumerate([voices[0], *voices]):
        try:
            out.unlink(missing_ok=True)
            _run(_save(text, voice, out))
            if not out.exists() or out.stat().st_size == 0:
                raise RuntimeError("edge-tts wrote no audio")
            if i == 1:
                warnings.append(f"retry: {voice} needed a second try ({errors[-1]}).")
            elif i > 1:
                warnings.append(f"FALLBACK: voice {voices[0]} failed twice ({errors[-1]}); used {voice}.")
            return VoiceResult(path=str(out), voice=voice, warnings=warnings)
        except Exception as exc:  # noqa: BLE001
            msg = "timeout" if isinstance(exc, asyncio.TimeoutError) else f"{type(exc).__name__}: {str(exc)[:150]}"
            errors.append(f"{voice}: {msg}")
    out.unlink(missing_ok=True)
    return VoiceResult(error="edge-tts failed: " + "; ".join(errors),
                       warnings=["FALLBACK: no voice reply (edge-tts failed); show the Urdu text only."])


def speak(urdu: str, run_id: str) -> Optional[str]:
    """Urdu text -> files/<run_id>/reply.mp3. Returns the path, or None if no voice could be made."""
    return speak_detail(urdu, run_id).path
