"""Tests for backend/tools/listen.py.

No real Gemini calls: gemini.ask_json is replaced by a fake. ffmpeg IS run on a
small generated tone (it is a local program, not a paid API) so the audio
conversion is tested for real.
"""

from __future__ import annotations

import shutil
import subprocess
import wave

import pytest

from backend import config, gemini
from backend.tools import listen

HAS_FFMPEG = shutil.which(config.FFMPEG) is not None


def fake_gemini(monkeypatch, answer, error="ServerError: 503 overloaded"):
    """Replace gemini.ask_json. answer: dict (Gemini reply) or None (failure). Returns the call log."""
    calls = []

    def fake_ask_json(parts, schema_model, **kw):
        calls.append(parts)
        if answer is None:
            gemini.last_error = error
            return None
        gemini.last_error = None
        return schema_model(**answer)

    monkeypatch.setattr(gemini, "ask_json", fake_ask_json)
    return calls


@pytest.fixture
def m4a(tmp_path):
    """A 1-second 440 Hz tone saved as AAC .m4a (like a WhatsApp voice note)."""
    if not HAS_FFMPEG:
        pytest.skip("ffmpeg not installed")
    path = tmp_path / "note.m4a"
    subprocess.run([config.FFMPEG, "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
                    "sine=frequency=440:duration=1", "-ac", "2", "-ar", "44100", "-c:a", "aac", str(path)],
                   check=True, timeout=20)
    return path


WATER_WHEAT = {"transcript": "میری گندم کو پانی لگاؤں یا انتظار کروں؟", "language": "urdu",
               "wants_water": True, "crop": "wheat", "summary_en": "Asks whether to water his wheat."}


# ------------------------------------------------------------------ audio conversion


def test_to_wav_makes_16k_mono(m4a, tmp_path):
    out = tmp_path / "out.wav"
    listen.to_wav(m4a, out)
    with wave.open(str(out)) as w:
        assert w.getnchannels() == 1
        assert w.getframerate() == 16000
        assert w.getsampwidth() == 2
        assert 0.9 < w.getnframes() / 16000 < 1.2


@pytest.mark.skipif(not HAS_FFMPEG, reason="ffmpeg not installed")
@pytest.mark.parametrize("fmt,codec", [("webm", "libopus"), ("ogg", "libopus"), ("mp3", "libmp3lame")])
def test_to_wav_other_browser_formats(tmp_path, fmt, codec):
    src = tmp_path / f"note.{fmt}"
    subprocess.run([config.FFMPEG, "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
                    "sine=frequency=300:duration=1", "-c:a", codec, str(src)], check=True, timeout=20)
    out = tmp_path / "out.wav"
    listen.to_wav(src, out)
    with wave.open(str(out)) as w:
        assert (w.getnchannels(), w.getframerate()) == (1, 16000)


def test_to_wav_rejects_missing_and_broken_files(tmp_path):
    with pytest.raises(RuntimeError, match="missing or empty"):
        listen.to_wav(tmp_path / "nope.webm", tmp_path / "o.wav")
    bad = tmp_path / "bad.webm"
    bad.write_bytes(b"this is not audio at all" * 10)
    if HAS_FFMPEG:
        with pytest.raises(RuntimeError, match="could not convert"):
            listen.to_wav(bad, tmp_path / "o.wav")


def test_to_wav_ffmpeg_missing(monkeypatch, tmp_path):
    src = tmp_path / "a.m4a"
    src.write_bytes(b"x" * 100)
    monkeypatch.setattr(config, "FFMPEG", "ffmpeg_that_does_not_exist_123")
    with pytest.raises(RuntimeError, match="ffmpeg not found"):
        listen.to_wav(src, tmp_path / "o.wav")


# ------------------------------------------------------------------ voice note with a fake Gemini


def test_voice_note_sends_wav_audio_to_gemini(monkeypatch, m4a):
    calls = fake_gemini(monkeypatch, WATER_WHEAT)
    req = listen.understand(m4a, None, "wheat")
    assert req.source == "gemini_audio"
    assert req.wants_water and not req.wants_leaf and not req.wants_spray
    assert req.crop == "wheat" and req.language == "urdu"
    assert req.transcript.startswith("میری گندم")
    assert req.warnings == [] and req.error is None
    audio = calls[0][0]  # first part is the audio
    assert audio.inline_data.mime_type == "audio/wav"
    assert audio.inline_data.data[:4] == b"RIFF"
    assert "wheat" in calls[0][1]  # crop hint is in the prompt


def test_punjabi_voice_note_leaf_and_spray(monkeypatch, m4a):
    fake_gemini(monkeypatch, {"transcript": "مونجی دے پتیاں تے بھورے داغ نیں، ایہہ سپرے ٹھیک اے؟",
                              "language": "punjabi", "wants_leaf": True, "wants_spray": True, "crop": "rice",
                              "summary_en": "Brown spots on paddy; asks if this spray is right."})
    req = listen.understand(m4a, None, "rice", has_leaf_photo=True, has_bottle_photo=True)
    assert (req.wants_water, req.wants_leaf, req.wants_spray) == (False, True, True)
    assert req.language == "punjabi" and req.crop == "rice"


def test_photos_add_leaf_and_spray_to_what_was_heard(monkeypatch, m4a):
    fake_gemini(monkeypatch, WATER_WHEAT)
    req = listen.understand(m4a, None, "wheat", has_leaf_photo=True, has_bottle_photo=True)
    assert req.wants_water and req.wants_leaf and req.wants_spray


def test_screen_crop_wins_over_heard_crop(monkeypatch, m4a):
    fake_gemini(monkeypatch, {**WATER_WHEAT, "crop": "rice"})
    req = listen.understand(m4a, None, "wheat")
    assert req.crop == "wheat"
    assert any("rice" in w and "using wheat" in w for w in req.warnings)


def test_heard_crop_used_when_no_crop_picked(monkeypatch, m4a):
    fake_gemini(monkeypatch, WATER_WHEAT)
    assert listen.understand(m4a, None, None).crop == "wheat"


@pytest.mark.parametrize("days,expected", [(10, 10), (0, 0), (-3, None), (400, None)])
def test_days_since_water_checked(monkeypatch, m4a, days, expected):
    fake_gemini(monkeypatch, {**WATER_WHEAT, "days_since_water": days})
    req = listen.understand(m4a, None, "wheat")
    assert req.days_since_water == expected
    assert (expected is None) == any("Ignored days" in w for w in req.warnings)


def test_devanagari_transcript_rewritten_in_urdu_script(monkeypatch, m4a):
    answers = iter([{**WATER_WHEAT, "transcript": "मेरी गंदम को पानी", "language": "roman_urdu"},
                    {"transcript": "میری گندم کو پانی"}])
    calls = []

    def fake_ask_json(parts, schema_model, **kw):
        calls.append(parts)
        return schema_model(**next(answers))

    monkeypatch.setattr(gemini, "ask_json", fake_ask_json)
    req = listen.understand(m4a, None, "wheat")
    assert req.transcript == "میری گندم کو پانی"
    assert req.language == "urdu"  # speech is never "roman_urdu"
    assert len(calls) == 2 and calls[1][1] == "मेरी गंदम को पानी"  # 2nd call is text only
    assert any("rewritten in Urdu script" in w for w in req.warnings)


def test_devanagari_rewrite_failure_keeps_text_and_warns(monkeypatch, m4a):
    answers = iter([{**WATER_WHEAT, "transcript": "मेरी गंदम को पानी"}, None])

    def fake_ask_json(parts, schema_model, **kw):
        a = next(answers)
        return schema_model(**a) if a else None

    monkeypatch.setattr(gemini, "ask_json", fake_ask_json)
    req = listen.understand(m4a, None, "wheat")
    assert req.transcript == "मेरी गंदम को पानी" and req.wants_water
    assert any("rewrite failed" in w for w in req.warnings)


def test_nothing_asked_means_daily_water_check(monkeypatch, m4a):
    fake_gemini(monkeypatch, {"transcript": "السلام علیکم", "language": "urdu", "summary_en": "Greeting."})
    req = listen.understand(m4a, None, "wheat")
    assert req.wants_water and not req.wants_leaf and not req.wants_spray
    assert any("daily water check" in w for w in req.warnings)


def test_voice_plus_typed_text_both_count(monkeypatch, m4a):
    fake_gemini(monkeypatch, WATER_WHEAT)
    req = listen.understand(m4a, "ye spray theek hai?", "wheat")
    assert req.wants_water and req.wants_spray
    assert "typed: ye spray theek hai?" in req.transcript


# ------------------------------------------------------------------ fallbacks


def test_gemini_failure_on_voice_falls_back_to_photos(monkeypatch, m4a):
    fake_gemini(monkeypatch, None)
    req = listen.understand(m4a, None, "wheat", has_leaf_photo=True)
    assert req.source == "photos" and req.wants_leaf
    assert any(w.startswith("FALLBACK: voice note not understood") for w in req.warnings)
    assert "503" in req.error


def test_gemini_failure_on_voice_uses_typed_text_keywords(monkeypatch, m4a):
    fake_gemini(monkeypatch, None)
    req = listen.understand(m4a, "kanak de patte peele ho gaye, kehri dawai laawan?", None)
    assert req.source == "keywords"
    assert req.wants_leaf and req.wants_spray and not req.wants_water
    assert req.crop == "wheat" and req.language == "roman_urdu"
    assert sum(w.startswith("FALLBACK") for w in req.warnings) == 2


def test_broken_audio_file_does_not_crash(monkeypatch, tmp_path):
    calls = fake_gemini(monkeypatch, WATER_WHEAT)
    bad = tmp_path / "bad.webm"
    bad.write_bytes(b"not audio" * 20)
    req = listen.understand(bad, None, "rice", has_bottle_photo=True)
    assert calls == []  # Gemini never called with a broken file
    assert req.source == "photos" and req.wants_spray and req.crop == "rice"
    assert req.error and any("FALLBACK" in w for w in req.warnings)


def test_missing_audio_file_does_not_crash(monkeypatch, tmp_path):
    fake_gemini(monkeypatch, WATER_WHEAT)
    req = listen.understand(tmp_path / "gone.m4a", None, "wheat")
    assert req.source == "photos" and req.wants_water and "missing" in req.error


# ------------------------------------------------------------------ typed text


def test_roman_urdu_text_goes_to_gemini(monkeypatch):
    calls = fake_gemini(monkeypatch, {"transcript": "gandum ko pani doon?", "language": "roman_urdu",
                                      "wants_water": True, "crop": "wheat", "summary_en": "Water?"})
    req = listen.understand(None, "gandum ko pani doon?", "wheat")
    assert req.source == "gemini_text" and req.language == "roman_urdu" and req.wants_water
    assert "gandum ko pani doon?" in calls[0][0]


def test_text_gemini_failure_uses_urdu_keywords(monkeypatch):
    fake_gemini(monkeypatch, None)
    req = listen.understand(None, "گندم کے پتوں پر زرد داغ ہیں اور بارش کب ہوگی", "wheat")
    assert req.source == "keywords" and req.language == "urdu"
    assert req.wants_leaf and req.wants_water and not req.wants_spray
    assert req.warnings[0].startswith("FALLBACK: typed message read with keyword rules")


# ------------------------------------------------------------------ no audio, no text


@pytest.mark.parametrize("leaf,bottle,expected", [
    (True, False, (False, True, False)),
    (False, True, (False, False, True)),
    (True, True, (False, True, True)),
    (False, False, (True, False, False)),
])
def test_no_voice_no_text_uses_photos(monkeypatch, leaf, bottle, expected):
    calls = fake_gemini(monkeypatch, WATER_WHEAT)
    req = listen.understand(None, "   ", "rice", has_leaf_photo=leaf, has_bottle_photo=bottle)
    assert calls == []  # no Gemini call when there is nothing to listen to
    assert (req.wants_water, req.wants_leaf, req.wants_spray) == expected
    assert req.source == "photos" and req.crop == "rice" and req.error is None
    assert not any("FALLBACK" in w for w in req.warnings)


# ------------------------------------------------------------------ keyword helper


@pytest.mark.parametrize("text,water,leaf,spray,crop", [
    ("munji nu paani kad laawan?", True, False, False, "rice"),
    ("gehun ke patte par daag", False, True, False, "wheat"),
    ("ye botal wali dawai theek hai", False, False, True, None),
    ("دھان پر سپرے کب کروں", False, False, True, "rice"),
    ("gandum aur chawal dono", False, False, False, None),  # two crops -> no crop
])
def test_keyword_intent(text, water, leaf, spray, crop):
    kw = listen.keyword_intent(text)
    assert (kw["wants_water"], kw["wants_leaf"], kw["wants_spray"], kw["crop"]) == (water, leaf, spray, crop)
