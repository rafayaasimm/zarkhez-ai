"""Reply writer: one short Urdu instruction (plus English) from the facts.

CLAUDE.md section 5.9 and the safety rules in section 6.

How it works ("Gemini understands; plain code decides"):
1. prepare_facts() turns the module results (request, water, leaf, bottle,
   spray) into a small facts dict. Plain code decides WHAT must be said and
   writes it as fixed Urdu + English sentences ("points"); dates and spray
   times are turned into Urdu words here, so Gemini never does date maths.
2. Gemini rewrites those points as at most 3 short, simple Urdu sentences
   (Urdu script) plus English, using ONLY the facts.
3. check_reply() (plain Python) rejects the answer if it has a chemical
   amount (a number followed by ml / gram / litre / kg / spoon / packet ...,
   in English, Roman Urdu or Urdu), more than 3 sentences, no "follow the
   label and confirm with your agriculture officer" when a spray is involved, no "یقین نہیں" (not sure) when the leaf verdict
   is not_sure, no "do not spray" when the bottle is the wrong type, or text
   that is not in Urdu script.
4. A rejected answer is regenerated once (Gemini is told what was wrong).
   If that also fails, or Gemini is down, the template reply (the points
   themselves) is used and flagged in warnings.

The Urdu sentences here and Gemini's Urdu need a native-speaker review.
Never raises.
"""

from __future__ import annotations

import json
import re
from datetime import date, datetime
from typing import Any, Optional

from pydantic import BaseModel

from backend import gemini
from backend.schemas import Reply

MAX_SENTENCES = 3

# ------------------------------------------------------------------ Urdu words (native-speaker review needed)

CROP_UR = {"wheat": "گندم", "rice": "دھان"}
DISEASE = {  # model label -> (Urdu, English)
    "Wheat___Yellow_Rust": ("پیلی کنگی", "yellow rust"),
    "Wheat___Brown_Rust": ("بھوری کنگی", "brown rust"),
    "Rice___Brown_Spot": ("بھورے دھبوں کی بیماری", "brown spot"),
    "Rice___Leaf_Blast": ("بلاسٹ کی بیماری", "leaf blast"),
}
PRODUCT_UR = {
    "fungicide": "پھپھوندی مار دوا (فنگسائیڈ)",
    "insecticide": "کیڑے مار دوا",
    "herbicide": "جڑی بوٹی مار دوا",
    "fertilizer": "کھاد",
}
WEEKDAY_UR = ["پیر", "منگل", "بدھ", "جمعرات", "جمعہ", "ہفتہ", "اتوار"]  # Monday first, like date.weekday()
WEEKDAY_EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

OFFICER_UR = "لیبل پر لکھی ہدایات پر عمل کریں اور اپنے زرعی افسر سے تصدیق کریں۔"
OFFICER_EN = "Follow the label and confirm with your agriculture officer."
OFFICER_ASK_UR = "کوئی بھی سپرے کرنے سے پہلے اپنے زرعی افسر سے مشورہ کریں اور لیبل پر لکھی ہدایات پر عمل کریں۔"
OFFICER_ASK_EN = "Before any spray, ask your agriculture officer and follow the label."

# ------------------------------------------------------------------ safety check: chemical amounts

_DIGITS = r"[0-9۰-۹٠-٩]+(?:[.,٫][0-9۰-۹٠-٩]+)?|[½¼¾]"
_NUMBER_WORDS = (
    # English
    r"one|two|three|four|five|six|seven|eight|nine|ten|twenty|hundred|half|quarter|dozen"
    # Roman Urdu / Punjabi
    r"|ek|teen|char|chaar|panch|paanch|chay|che|saat|aath|das|bees|sau|aadha|adha|aadhi|adhi|dedh|dairh|dhai|sawa|pao|paao"
    # Urdu script
    r"|ایک|دو|تین|چار|پانچ|چھ|سات|آٹھ|نو|دس|بیس|سو|آدھا|آدھی|آدھے|ڈیڑھ|ڈھائی|سوا|پاؤ"
)
# Units that are a dose after a digit OR a number word ("2 ml", "ایک چمچ", "do packet").
_STRONG_UNITS = (
    r"ml|mls|millilit(?:re|er)s?|l|lt|ltr|ltrs|lit(?:re|er)s?|g|gm|gms|gr|grams?|grammes?|kg|kgs|kilos?|kilograms?"
    r"|mg|milligrams?|cc|oz|ounces?|tbsp|tsp|tablespoons?|teaspoons?|spoons?|spoonfuls?|cups?|packets?|packs?"
    r"|sachets?|pouch(?:es)?|drops?|capfuls?|caps?|chamm?ach|chamm?ache|chamm?achay|dhakk?an|paket|pakit"
    r"|ملی\s*لیٹر|ملی\s*گرام|لیٹر|لٹر|کلو\s*گرام|کلو(?!\s*میٹر)|گرام|چمچ|چمچہ|چمچے|چمچوں|پیکٹ|پیکٹس|ساشے|ڈھکن"
    r"|کپ|قطرے|قطرہ|سی\s*سی|ایم\s*ایل|اونس"
)
# Units that are a dose only after a digit: "2 bottles" is a dose, but "ایک بوتل" just means "a bottle".
_WEAK_UNITS = r"bottles?|botal|bags?|sacks?|bori|cans?|tins?|boxes|بوتل|بوتلیں|بوتلوں|بوری|بوریاں|ڈبہ|ڈبے|تھیلا|تھیلے"

_END = r"(?![\w])"  # unit must end here (so "kilometre", "کلومیٹر", "lakh" are not units)
_GAP = r"\s*(?:-|/)?\s*"
DOSE_RE = re.compile(
    rf"(?:(?<![\w.])(?:{_DIGITS})|\b(?:{_NUMBER_WORDS})(?:\s+an?)?){_GAP}(?:{_STRONG_UNITS}){_END}"
    rf"|(?<![\w.])(?:{_DIGITS}){_GAP}(?:{_WEAK_UNITS}){_END}",
    re.IGNORECASE,
)

_SENTENCE_END = re.compile(r"[۔.!?؟]+(?=\s|$)")
_URDU_LETTER = re.compile(r"[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿]")
_LATIN_LETTER = re.compile(r"[A-Za-z]")
_DEVANAGARI = re.compile(r"[ऀ-ॿ]")


def find_doses(text: str) -> list[str]:
    """Every chemical amount in text: a number (digits or a number word) followed by a unit."""
    return [m.group(0).strip() for m in DOSE_RE.finditer(text or "")]


def count_sentences(text: str) -> int:
    """Sentences = pieces ending in ۔ . ! ? ؟ (a last piece without a full stop also counts)."""
    text = (text or "").strip()
    if not text:
        return 0
    pieces = [p for p in _SENTENCE_END.split(text) if p.strip()]
    return len(pieces)


def check_reply(urdu: str, english: str, facts: dict) -> list[str]:
    """Plain-Python safety check. Returns the problems found (empty list = reply is OK)."""
    problems = []
    urdu, english = (urdu or "").strip(), (english or "").strip()
    if not urdu or not english:
        problems.append("Urdu or English text is empty.")
        return problems
    for lang, text in (("Urdu", urdu), ("English", english)):
        doses = find_doses(text)
        if doses:
            problems.append(f"{lang} text gives a chemical amount ({', '.join(doses)}); never give a dose or quantity.")
        n = count_sentences(text)
        if n > MAX_SENTENCES:
            problems.append(f"{lang} text has {n} sentences; at most {MAX_SENTENCES}.")
    urdu_letters, latin_letters = len(_URDU_LETTER.findall(urdu)), len(_LATIN_LETTER.findall(urdu))
    if _DEVANAGARI.search(urdu) or urdu_letters < 0.85 * (urdu_letters + latin_letters):
        problems.append("Urdu text must be in Urdu script (no Hindi or Latin letters).")
    if facts.get("spray_involved"):
        if "افسر" not in urdu:
            problems.append("A spray is involved: the Urdu must say to confirm with the agriculture officer (زرعی افسر).")
        if "officer" not in english.lower():
            problems.append("A spray is involved: the English must say to confirm with the agriculture officer.")
        if "لیبل" not in urdu or "label" not in english.lower():
            problems.append("A spray is involved: say to follow the label (لیبل پر لکھی ہدایات پر عمل کریں / follow the label).")
    if facts.get("leaf_verdict") == "not_sure":
        if "یقین نہیں" not in urdu:
            problems.append("Leaf verdict is not_sure: the Urdu must say 'یقین نہیں' (not sure).")
        if "not sure" not in english.lower():
            problems.append("Leaf verdict is not_sure: the English must say 'not sure'.")
    if facts.get("spray_verdict") == "wrong_type":
        if "نہ کریں" not in urdu and "مت کریں" not in urdu:
            problems.append("Bottle is the wrong type: the Urdu must clearly say not to spray it (... نہ کریں).")
        if not re.search(r"\b(do not|don't|dont)\b", english.lower()):
            problems.append("Bottle is the wrong type: the English must say 'do not spray'.")
    return problems


# ------------------------------------------------------------------ facts: what must be said (plain code)


def _plain(obj: Any) -> Optional[dict]:
    """Pydantic model or dict -> dict (None stays None)."""
    if obj is None:
        return None
    if isinstance(obj, BaseModel):
        return obj.model_dump()
    return dict(obj)


def _today(value: Any) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str) and value:
        return date.fromisoformat(value[:10])
    return datetime.now().date()


def day_words(day: str, today: date) -> tuple[str, str]:
    """'2026-11-28' -> ('کل', 'tomorrow'); 'today', 'the day after tomorrow', else the weekday."""
    d = date.fromisoformat(day[:10])
    diff = (d - today).days
    if diff == 0:
        return "آج", "today"
    if diff == 1:
        return "کل", "tomorrow"
    if diff == 2:
        return "پرسوں", "the day after tomorrow"
    return f"{WEEKDAY_UR[d.weekday()]} کو", f"on {WEEKDAY_EN[d.weekday()]}"


def time_words(stamp: str, today: date) -> tuple[str, str]:
    """'2026-11-28T08:00' -> ('کل صبح 8 بجے', 'tomorrow at 8 am')."""
    day_ur, day_en = day_words(stamp[:10], today)
    hour = int(stamp[11:13])
    h12 = hour if hour <= 12 else hour - 12
    if hour < 12:
        part = "صبح"
    elif hour < 16:
        part = "دوپہر"
    else:
        part = "سہ پہر"
    ampm = "am" if hour < 12 else "pm"
    return f"{day_ur} {part} {h12} بجے", f"{day_en} at {h12} {ampm}"


def _leaf_spray_point(leaf: Optional[dict], spray: Optional[dict], bottle: Optional[dict],
                      window: Optional[dict], crop: Optional[str], today: date) -> Optional[tuple[str, str]]:
    """One sentence for the leaf and the bottle together (keeps the reply within 3 sentences)."""
    verdict = (leaf or {}).get("verdict")
    sv = (spray or {}).get("verdict")
    label = (leaf or {}).get("label") or "none"
    dis_ur, dis_en = DISEASE.get(label, (None, None))
    crop_ur = CROP_UR.get(crop or "", "فصل")
    crop_en = crop or "crop"
    ptype, needed = (spray or {}).get("product_type"), (spray or {}).get("needed_type")
    p_ur, n_ur = PRODUCT_UR.get(ptype or ""), PRODUCT_UR.get(needed or "")
    p_en, n_en = (ptype or "").replace("_", " "), (needed or "").replace("_", " ")
    name = (bottle or {}).get("product_name_urdu") or None
    name_en = (bottle or {}).get("product_name") or None
    this_ur = f"یہ {name} والی بوتل" if name else "یہ بوتل"
    this_en = f"this bottle ({name_en})" if name_en else "this bottle"

    if verdict == "retake":
        if spray:
            return ("پتے کی تصویر صاف نہیں آئی، دن کی روشنی میں ایک پتے کی قریب سے نئی تصویر بھیجیں اور تب تک کوئی سپرے نہ کریں۔",
                    "The leaf photo was not clear; send a new close photo of one leaf in daylight, and do not spray until then.")
        return ("پتے کی تصویر صاف نہیں آئی، دن کی روشنی میں ایک پتے کی قریب سے نئی تصویر بھیجیں۔",
                "The leaf photo was not clear; send a new close photo of one leaf in daylight.")
    if verdict == "not_sure":
        if dis_ur:
            return (f"مجھے یقین نہیں کہ پتے پر کون سی بیماری ہے، ہو سکتا ہے {dis_ur} ہو۔",
                    f"I am not sure what is wrong with the leaf; it might be {dis_en}.")
        return ("مجھے یقین نہیں کہ پتے پر کون سی بیماری ہے۔", "I am not sure what is wrong with the leaf.")
    if verdict == "healthy":
        return (f"آپ کی {crop_ur} کا پتا صحت مند لگ رہا ہے، ابھی کسی سپرے کی ضرورت نہیں۔",
                f"Your {crop_en} leaf looks healthy, so no spray is needed now.")
    if verdict == "confident" and dis_ur:
        if sv == "wrong_type" and p_ur and n_ur:
            return (f"پتے پر {dis_ur} لگ رہی ہے جس کے لیے {n_ur} چاہیے، لیکن {this_ur} {p_ur} ہے، اس لیے یہ سپرے نہ کریں۔",
                    f"The leaf shows {dis_en}, which needs a {n_en}, but {this_en} is a {p_en}, so do not spray it.")
        if sv == "match" and p_ur:
            if window and window.get("ok") and window.get("start"):
                when_ur, when_en = time_words(window["start"], today)
                return (f"پتے پر {dis_ur} لگ رہی ہے اور {this_ur} اس کے لیے صحیح قسم کی دوا ہے، سپرے {when_ur} کریں۔",
                        f"The leaf shows {dis_en} and {this_en} is the right type for it; spray {when_en}.")
            return (f"پتے پر {dis_ur} لگ رہی ہے اور {this_ur} صحیح قسم کی دوا ہے، لیکن اگلے تین دن موسم کی وجہ سے سپرے نہ کریں۔",
                    f"The leaf shows {dis_en} and {this_en} is the right type, but do not spray in the next 3 days because of the weather.")
        if sv == "need_bottle" and n_ur:
            return (f"پتے پر {dis_ur} لگ رہی ہے جس کے لیے {n_ur} چاہیے، دوا کی بوتل کے لیبل کی صاف تصویر بھیجیں۔",
                    f"The leaf shows {dis_en}, which needs a {n_en}; send a clear photo of the bottle label.")
        return (f"پتے پر {dis_ur} لگ رہی ہے۔", f"The leaf shows {dis_en}.")
    return None


def _water_point(water: Optional[dict], crop: Optional[str], today: date) -> Optional[tuple[str, str]]:
    """One sentence for water or wait."""
    if not water:
        return None
    decision = water.get("decision")
    if decision == "wait":
        first = water.get("first_rain_day")
        if first:
            day_ur, day_en = day_words(first, today)
            return (f"{day_ur} سے بارش متوقع ہے، اس لیے ابھی پانی نہ لگائیں اور بارش کا انتظار کریں۔",
                    f"Rain is expected from {day_en}, so do not water now; wait for the rain.")
        return ("اگلے تین دن میں بارش متوقع ہے، اس لیے ابھی پانی نہ لگائیں اور بارش کا انتظار کریں۔",
                "Rain is expected in the next 3 days, so do not water now; wait for the rain.")
    if decision == "water_within_2_days":
        return ("بارش کی امید کم ہے، اگلے دو دن میں فصل کو پانی لگائیں۔",
                "Little rain is expected, so water the crop within 2 days.")
    if decision == "no_water_needed":
        return ("ابھی پانی لگانے کی ضرورت نہیں، اس ہفتے فصل کو کم پانی چاہیے۔",
                "No watering is needed now; the crop needs little water this week.")
    return None


def prepare_facts(facts: dict) -> dict:
    """Turn the raw module results into the small facts dict for the reply.

    facts may hold: request (FarmerRequest), water (WaterResult), leaf (LeafResult),
    bottle (BottleInfo), spray (SprayResult), crop, today (date or 'YYYY-MM-DD').
    Models or dicts are both fine; missing parts are skipped. A dict that was
    already prepared (has 'points') is returned unchanged.
    """
    if "points" in facts:
        return facts
    request = _plain(facts.get("request")) or {}
    water = _plain(facts.get("water"))
    leaf = _plain(facts.get("leaf"))
    bottle = _plain(facts.get("bottle"))
    spray = _plain(facts.get("spray"))
    crop = facts.get("crop") or request.get("crop") or (water or {}).get("crop")
    today = _today(facts.get("today"))
    window = (water or {}).get("spray_window")

    spray_involved = bool(spray and spray.get("officer_line", True) and spray.get("verdict") != "not_needed") \
        or bool(bottle and (bottle.get("product_type") or "unknown") != "unknown" and not spray)

    points = []
    ls = _leaf_spray_point(leaf, spray, bottle, window, crop, today)
    if ls:
        points.append(ls)
    wp = _water_point(water, crop, today)
    if wp:
        points.append(wp)
    if spray_involved:
        points.append((OFFICER_ASK_UR, OFFICER_ASK_EN) if (spray or {}).get("verdict") == "ask_officer"
                      else (OFFICER_UR, OFFICER_EN))
    if not points:
        points.append(("آپ کا سوال سمجھ نہیں آیا، براہ کرم دوبارہ بتائیں۔",
                       "I did not understand the question; please tell me again."))

    label = (leaf or {}).get("label") or "none"
    return {
        "crop": crop,
        "crop_ur": CROP_UR.get(crop or ""),
        "farmer_said": request.get("transcript") or None,
        "leaf_verdict": (leaf or {}).get("verdict"),
        "disease_ur": DISEASE.get(label, (None, None))[0],
        "disease_en": DISEASE.get(label, (None, None))[1],
        "spray_verdict": (spray or {}).get("verdict"),
        "bottle_type": (spray or {}).get("product_type") or (bottle or {}).get("product_type"),
        "needed_type": (spray or {}).get("needed_type"),
        "bottle_name": (bottle or {}).get("product_name"),
        "bottle_name_urdu": (bottle or {}).get("product_name_urdu"),
        "water_decision": (water or {}).get("decision"),
        "rice_standing_water_note": crop == "rice" and bool(water),
        "spray_involved": spray_involved,
        "points": [{"urdu": u, "english": e} for u, e in points],
    }


def template_reply(facts: dict) -> tuple[str, str]:
    """The fixed sentences from plain code (always within 3 sentences, never a dose)."""
    facts = prepare_facts(facts)
    pts = facts["points"][:MAX_SENTENCES]
    return " ".join(p["urdu"] for p in pts), " ".join(p["english"] for p in pts)


# ------------------------------------------------------------------ Gemini


class _GeminiReply(BaseModel):
    urdu: str
    english: str


SYSTEM_PROMPT = (
    "You write short voice-note replies for small wheat and rice farmers near Chiniot and Faisalabad, Pakistan. "
    "Many cannot read well, so the Urdu will be read aloud. Rules:\n"
    f"- 'urdu': at most {MAX_SENTENCES} short sentences, Urdu script only, simple everyday village Urdu, "
    "friendly and respectful (آپ). No English words except a product name.\n"
    "- 'english': the same message in plain English, same number of sentences.\n"
    "- Use ONLY the facts and points given. Say every point. Do not add any new fact, disease, product, day, "
    "time, cause or advice.\n"
    "- NEVER give any dose, quantity or amount of any chemical, spray or fertilizer (no ml, grams, litres, "
    "spoons, packets, bottles per acre). Name only the type of product.\n"
    "- No numbers except the spray time already in the points. Write times like '8 am' (no dots).\n"
    "- If a point says not sure (یقین نہیں), keep 'یقین نہیں' and 'not sure' and do not sound certain.\n"
    "- If a point mentions the label (لیبل) and the agriculture officer (زرعی افسر), keep both.\n"
)


def _prompt(facts: dict, problems: Optional[list[str]] = None) -> str:
    shown = {k: v for k, v in facts.items() if v not in (None, False, "")}
    text = (
        "Facts (JSON):\n" + json.dumps(shown, ensure_ascii=False, indent=1) + "\n\n"
        "The 'points' are what must be said, in this order. Join or shorten them into at most "
        f"{MAX_SENTENCES} short sentences; you may make the wording more natural but keep the meaning."
    )
    if problems:
        text += "\n\nYour last reply was rejected for these reasons; fix them:\n- " + "\n- ".join(problems)
    return text


def write_reply(facts: dict) -> Reply:
    """Write the Urdu + English reply from the facts (see the module docstring). Never raises.

    At most 2 Gemini answers are used (first + one regeneration); ask_json itself
    has a 20 s timeout and one retry for network/overload errors.
    """
    try:
        facts = prepare_facts(facts)
    except Exception as exc:  # noqa: BLE001 - bad facts must not crash the agent
        return Reply(urdu="معذرت، ابھی جواب نہیں بن سکا، تھوڑی دیر بعد دوبارہ کوشش کریں۔",
                     english="Sorry, no reply could be made right now; please try again soon.",
                     source="template", error=f"bad facts: {type(exc).__name__}: {exc}",
                     warnings=["FALLBACK: facts could not be read; generic reply used."])
    seen: list[str] = []
    for attempt in range(2):
        answer = gemini.ask_json([_prompt(facts, list(seen) if attempt else None)], _GeminiReply,
                                 system=SYSTEM_PROMPT, temperature=0.2)
        if answer is None:
            urdu, english = template_reply(facts)
            return Reply(urdu=urdu, english=english, source="template", problems=seen,
                         error=f"Gemini unavailable: {gemini.last_error or 'no answer'}",
                         warnings=["FALLBACK: Gemini did not answer; template reply used."])
        urdu, english = answer.urdu.strip(), answer.english.strip()
        problems = check_reply(urdu, english, facts)
        if not problems:
            return Reply(urdu=urdu, english=english, source="gemini_retry" if attempt else "gemini",
                         problems=seen,
                         warnings=["Gemini's first reply broke a safety rule; regenerated once."] if attempt else [])
        seen.extend(problems)
    urdu, english = template_reply(facts)
    return Reply(urdu=urdu, english=english, source="template", problems=seen,
                 warnings=["FALLBACK: Gemini's reply broke a safety rule twice; template reply used."])
