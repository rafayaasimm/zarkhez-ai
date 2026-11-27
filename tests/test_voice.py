"""Tests for backend/tools/voice.py: the main voice gets one retry before the backup voice.

edge-tts is replaced by a fake _save, so no internet is needed.
"""

from __future__ import annotations

from pathlib import Path

from backend.tools import voice

MAIN, BACKUP = "ur-PK-UzmaNeural", "ur-PK-AsadNeural"


def _fake_save(used: list[str], main_failures: int):
    """A fake _save: the main voice fails the first main_failures times, every other call writes a file."""

    async def fake_save(text, v, out: Path):
        used.append(v)
        if v == MAIN and used.count(MAIN) <= main_failures:
            raise RuntimeError("NoAudioReceived")
        out.write_bytes(b"ID3fake")

    return fake_save


def test_main_voice_works_on_second_try(monkeypatch, tmp_path):
    monkeypatch.setattr(voice, "FILES_DIR", tmp_path)
    used: list[str] = []
    monkeypatch.setattr(voice, "_save", _fake_save(used, main_failures=1))
    r = voice.speak_detail("سلام", "run_retry")
    assert used == [MAIN, MAIN]
    assert r.voice == MAIN and r.error is None
    assert Path(r.path).exists()
    assert not any("FALLBACK" in w for w in r.warnings)
    assert any(w.startswith("retry:") for w in r.warnings)


def test_main_voice_fails_twice_then_backup(monkeypatch, tmp_path):
    monkeypatch.setattr(voice, "FILES_DIR", tmp_path)
    used: list[str] = []
    monkeypatch.setattr(voice, "_save", _fake_save(used, main_failures=2))
    r = voice.speak_detail("سلام", "run_backup")
    assert used == [MAIN, MAIN, BACKUP]
    assert r.voice == BACKUP and Path(r.path).exists()
    assert any("FALLBACK" in w for w in r.warnings)
