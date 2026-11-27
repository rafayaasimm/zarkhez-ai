"""Listener: understand the farmer's voice note or typed message (CLAUDE.md section 5.8).

Steps:
1. Voice note (webm / ogg / m4a / mp3 / wav ...) -> ffmpeg -> 16 kHz mono wav.
2. Gemini listens to the wav (or reads the typed text) and fills a JSON schema:
   transcript in the farmer's own script, language, what he wants
   (water / leaf / spray), the crop he named, days since last watering if he
   said it, and a one-line English summary. If the transcript comes back in
   Hindi (Devanagari) script, one more text-only call rewrites it in Urdu script.
3. Plain code then DECIDES the final request:
   - a leaf photo means wants_leaf, a bottle photo means wants_spray;
   - the crop chosen on the screen (crop_hint) wins over the crop heard;
   - days_since_water must be a sensible whole number (0-60) or it is dropped;
   - if nothing at all is asked, we do the daily water check.

Fallbacks (flagged in `warnings`, never raises):
- Gemini fails on audio or text -> keyword rules on the typed text (Urdu script
  and Roman Urdu words), or only the photos when there is no text.
- ffmpeg fails (bad or empty file) -> same as above.
- No audio and no text -> intent from which photos exist.
"""

from __future__ import annotations

import logging
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Literal, Optional

from pydantic import BaseModel

from backend import config, gemini
from backend.schemas import FarmerRequest

log = logging.getLogger(__name__)

URDU_RE = re.compile(r"[؀-ۿ]")  # Arabic / Urdu / Shahmukhi letters
DEVANAGARI_RE = re.compile(r"[ऀ-ॿ]")  # Hindi script: wrong for our farmers
MAX_DAYS_SINCE_WATER = 60

SYSTEM_PROMPT = (
    "You help small wheat and rice farmers near Chiniot and Faisalabad, Pakistan. "
    "They speak Urdu, Punjabi (Shahmukhi) or Roman Urdu, often mixed with English farming words. "
    "You only report what the farmer actually said. Never invent details, numbers or crops."
)

TASK = """Work out what the farmer wants. Fill these fields:

- transcript: exactly what was said or written. Urdu and Punjabi in Urdu (Perso-Arabic / Shahmukhi) script,
  NEVER Devanagari / Hindi script. If the farmer typed Roman Urdu, keep his Roman Urdu as typed.
- language: urdu, punjabi, roman_urdu (typed in Latin letters), english, mixed, or unknown.
- wants_water: he asks about watering / irrigation / rain (paani, paani lagana, barish, کھال, پانی).
- wants_leaf: he asks what is wrong with the crop or leaves (spots, yellow, rust, disease, kungi, daag, bimari).
- wants_spray: he asks about a spray, medicine, chemical or bottle, or when to spray (spray, dawai, zehar, botal).
- crop: wheat (gandum, kanak, گندم, کنک) or rice (chawal, dhaan, munji, چاول, دھان, مونجی) if he names his crop,
  else null.
- days_since_water: whole number of days since the field was last watered, ONLY if he says it
  (e.g. "das din pehle paani lagaya" -> 10, "kal paani diya" -> 1). Else null.
- summary_en: one short English sentence saying what he wants.
"""


class _GeminiRequest(BaseModel):
    """What Gemini returns (schema sent to Gemini)."""

    transcript: str = ""
    language: Literal["urdu", "punjabi", "roman_urdu", "english", "mixed", "unknown"] = "unknown"
    wants_water: bool = False
    wants_leaf: bool = False
    wants_spray: bool = False
    crop: Optional[Literal["wheat", "rice"]] = None
    days_since_water: Optional[int] = None
    summary_en: str = ""


# ------------------------------------------------------------------ keyword fallback (plain code)

# Lower-case words; matched as substrings of the lower-cased text.
KEYWORDS: dict[str, tuple[str, ...]] = {
    "water": ("pani", "paani", "panee", "irrigat", "water", "barish", "baarish", "barsat",
              "پانی", "آبپاشی", "بارش", "مینہ", "کھال"),
    "leaf": ("patta", "patte", "pattay", "patay", "bimari", "beemari", "bemari", "daag", "dag ",
             "dhabb", "kungi", "kungee", "zard", "peela", "peeli", "rust", "disease", "spot", "leaf",
             "پتا", "پتے", "پتہ", "بیماری", "داغ", "دھبے", "کنگی", "زرد", "پیلا", "پیلی"),
    "spray": ("spray", "sprey", "dawai", "dawa", "dawaai", "zehar", "zeher", "botal", "bottle",
              "chemical", "سپرے", "اسپرے", "دوائی", "دوا", "زہر", "بوتل"),
}
CROP_WORDS: dict[str, tuple[str, ...]] = {
    "wheat": ("gandum", "gandam", "kanak", "gehun", "wheat", "گندم", "کنک", "کنڪ"),
    "rice": ("chawal", "chaawal", "dhaan", "dhan ", "munji", "monji", "paddy", "rice",
             "چاول", "دھان", "مونجی"),
}


def keyword_intent(text: str) -> dict:
    """Plain-code guess of the intent from typed words (Gemini fallback)."""
    low = f" {text.lower()} "
    found = {key: any(w in low for w in words) for key, words in KEYWORDS.items()}
    crops = [crop for crop, words in CROP_WORDS.items() if any(w in low for w in words)]
    return {
        "wants_water": found["water"],
        "wants_leaf": found["leaf"],
        "wants_spray": found["spray"],
        "crop": crops[0] if len(crops) == 1 else None,
    }


def detect_language(text: str) -> str:
    """Rough script check for typed text: Urdu script vs Latin letters."""
    if URDU_RE.search(text):
        return "urdu"
    if re.search(r"[A-Za-z]", text):
        return "roman_urdu"
    return "unknown"


# ------------------------------------------------------------------ audio conversion


def to_wav(audio_path: str | Path, out_path: str | Path) -> None:
    """Convert any audio file to 16 kHz mono 16-bit wav with ffmpeg (first AUDIO_MAX_S seconds).

    Raises RuntimeError with a short reason on failure (missing file, ffmpeg
    missing, bad audio, timeout).
    """
    audio_path = Path(audio_path)
    if not audio_path.is_file() or audio_path.stat().st_size == 0:
        raise RuntimeError(f"audio file missing or empty: {audio_path.name}")
    cmd = [config.FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-i", str(audio_path),
           "-t", str(config.AUDIO_MAX_S), "-vn", "-ac", "1", "-ar", "16000", "-sample_fmt", "s16",
           str(out_path)]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=config.FFMPEG_TIMEOUT_S)
    except FileNotFoundError as exc:
        raise RuntimeError("ffmpeg not found (install it or set FFMPEG_PATH)") from exc
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"ffmpeg took longer than {config.FFMPEG_TIMEOUT_S} s") from exc
    if proc.returncode != 0 or not Path(out_path).is_file() or Path(out_path).stat().st_size <= 44:
        err = (proc.stderr or "").strip().replace("\n", " ")[:200]
        raise RuntimeError(f"ffmpeg could not convert {audio_path.name}: {err or 'no audio'}")


def _ask_audio(audio_path: str | Path, crop_hint: Optional[str]) -> tuple[Optional[_GeminiRequest], str]:
    """Convert and send the voice note to Gemini. Returns (answer or None, error text)."""
    with tempfile.TemporaryDirectory(prefix="zarkhez_listen_") as tmp:
        wav = Path(tmp) / "voice.wav"
        try:
            to_wav(audio_path, wav)
        except RuntimeError as exc:
            return None, str(exc)
        parts = [gemini.audio_part(wav.read_bytes()), _prompt(crop_hint, "voice note")]
    answer = gemini.ask_json(parts, _GeminiRequest, system=SYSTEM_PROMPT)
    return answer, "" if answer else f"Gemini unavailable: {gemini.last_error or 'no answer'}"


class _Script(BaseModel):
    """Schema for the Urdu-script rewrite."""

    transcript: str = ""


RESCRIPT_PROMPT = (
    "This is a Pakistani farmer's Urdu/Punjabi speech, wrongly written in Hindi (Devanagari) script. "
    "Write the SAME words in Urdu (Perso-Arabic) script. Do not translate, add, drop or correct any word."
)


def to_urdu_script(transcript: str) -> Optional[str]:
    """One text-only Gemini call: rewrite a Devanagari transcript in Urdu script (None on failure)."""
    answer = gemini.ask_json([RESCRIPT_PROMPT, transcript], _Script, system=SYSTEM_PROMPT)
    if answer and URDU_RE.search(answer.transcript) and not DEVANAGARI_RE.search(answer.transcript):
        return answer.transcript.strip()
    return None


def fix_audio_answer(answer: _GeminiRequest) -> tuple[_GeminiRequest, list[str]]:
    """Plain-code fixes for a voice-note answer: spoken words are never 'roman_urdu';
    a Devanagari transcript is rewritten in Urdu script (one extra Gemini call)."""
    notes: list[str] = []
    if answer.language == "roman_urdu":
        answer.language = "urdu"
    if DEVANAGARI_RE.search(answer.transcript):
        fixed = to_urdu_script(answer.transcript)
        if fixed:
            notes.append("Transcript came back in Hindi script; rewritten in Urdu script.")
            answer.transcript = fixed
    return answer, notes


def _prompt(crop_hint: Optional[str], what: str) -> str:
    hint = f" The crop picked on his screen is {crop_hint}." if crop_hint else ""
    return f"This is the farmer's {what}.{hint}\n\n{TASK}"


# ------------------------------------------------------------------ plain-code decision


def finish(req: FarmerRequest, crop_hint: Optional[str], has_leaf_photo: bool,
           has_bottle_photo: bool) -> FarmerRequest:
    """Apply the plain-code rules (photos, crop, days, transcript script) to a request."""
    if has_leaf_photo:
        req.wants_leaf = True
    if has_bottle_photo:
        req.wants_spray = True
    hint = crop_hint if crop_hint in ("wheat", "rice") else None
    if hint and req.crop and req.crop != hint:
        req.warnings.append(f"Farmer mentioned {req.crop} but {hint} is picked on the screen; using {hint}.")
    req.crop = hint or req.crop
    if req.days_since_water is not None and not 0 <= req.days_since_water <= MAX_DAYS_SINCE_WATER:
        req.warnings.append(f"Ignored days since watering = {req.days_since_water} (not 0-{MAX_DAYS_SINCE_WATER}).")
        req.days_since_water = None
    if DEVANAGARI_RE.search(req.transcript):
        req.warnings.append("Transcript is in Hindi (Devanagari) script, not Urdu script (rewrite failed).")
    if not (req.wants_water or req.wants_leaf or req.wants_spray):
        req.wants_water = True
        req.warnings.append("No clear question found; doing the daily water check.")
    return req


def understand(audio_path: str | Path | None = None, text: Optional[str] = None,
               crop_hint: Optional[str] = None, has_leaf_photo: bool = False,
               has_bottle_photo: bool = False) -> FarmerRequest:
    """Understand the farmer's voice note and/or typed text. Never raises.

    Order: voice note via Gemini -> typed text via Gemini -> keyword rules on
    the text -> only the photos. Every step after the first one that was
    possible is flagged in warnings with "FALLBACK".
    """
    text = (text or "").strip() or None
    warnings: list[str] = []
    errors: list[str] = []

    if audio_path:
        answer, err = _ask_audio(audio_path, crop_hint)
        if answer:
            answer, notes = fix_audio_answer(answer)
            req = FarmerRequest(**answer.model_dump(), source="gemini_audio", warnings=notes)
            if text:
                req.transcript = f"{req.transcript} | typed: {text}".strip(" |")
                kw = keyword_intent(text)  # typed words can only add a question, never remove one
                req.wants_water |= kw["wants_water"]
                req.wants_leaf |= kw["wants_leaf"]
                req.wants_spray |= kw["wants_spray"]
            return finish(req, crop_hint, has_leaf_photo, has_bottle_photo)
        errors.append(err)
        warnings.append(f"FALLBACK: voice note not understood ({err}).")

    if text:
        answer = gemini.ask_json([_prompt(crop_hint, "typed message") + f"\n\nMessage:\n{text}"],
                                 _GeminiRequest, system=SYSTEM_PROMPT)
        if answer:
            req = FarmerRequest(**answer.model_dump(), source="gemini_text", warnings=warnings,
                                error="; ".join(errors) or None)
            req.transcript = req.transcript or text
            return finish(req, crop_hint, has_leaf_photo, has_bottle_photo)
        err = f"Gemini unavailable: {gemini.last_error or 'no answer'}"
        errors.append(err)
        warnings.append(f"FALLBACK: typed message read with keyword rules ({err}).")
        kw = keyword_intent(text)
        req = FarmerRequest(transcript=text, language=detect_language(text), source="keywords",
                            summary_en="Intent guessed from keywords in the typed message.",
                            warnings=warnings, error="; ".join(errors), **kw)
        return finish(req, crop_hint, has_leaf_photo, has_bottle_photo)

    if audio_path:
        warnings.append("FALLBACK: intent taken from the photos only.")
    req = FarmerRequest(source="photos", warnings=warnings, error="; ".join(errors) or None,
                        summary_en="No voice note or text; intent taken from the photos sent.")
    return finish(req, crop_hint, has_leaf_photo, has_bottle_photo)
