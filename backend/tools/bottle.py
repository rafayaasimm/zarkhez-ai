"""Bottle check: read the spray bottle's label with Gemini (CLAUDE.md section 5.6).

Gemini only READS: it copies the product name, the active ingredient names and
the words that say what kind of product it is, exactly as printed. It must
never invent text: anything not visible comes back as null.

Plain code then DECIDES the product type, in this order:
1. type words copied off the label (e.g. "Fungicide", "Insect Killer", "فنجی سائیڈ")
2. known active ingredients (small table below, e.g. mancozeb -> fungicide)
3. Gemini's own guess
and a label that is not readable always gives product_type "unknown".

Safety: we never return a dose or quantity. Strengths printed next to the
ingredients (e.g. "64%", "250 g/L") are removed from active_ingredient.
"""

from __future__ import annotations

import io
import logging
import re
from pathlib import Path
from typing import Optional

from PIL import Image, ImageOps
from pydantic import BaseModel, Field

from backend import gemini
from backend.schemas import BottleInfo, ProductType

log = logging.getLogger(__name__)

GEMINI_MAX_SIDE = 1600  # labels need more detail than leaves; still keeps tokens low
TYPES = ("fungicide", "insecticide", "herbicide", "fertilizer")

# Words on a label that say the product type (lower case; matched as substrings).
TYPE_WORDS: dict[str, tuple[str, ...]] = {
    "fungicide": ("fungicid", "fungal", "blight control", "فنجی سائیڈ", "فنجیسائیڈ",
                  "پھپھوندی", "پھپھوند کش"),
    "insecticide": ("insecticid", "insect killer", "kills insects", "bug killer", "miticide",
                    "کیڑے مار", "کیڑا مار", "حشرات کش"),
    "herbicide": ("herbicid", "weed killer", "weedkiller", "grass killer", "kills grass",
                  "جڑی بوٹی", "ندین کش", "نباتات کش"),
    "fertilizer": ("fertiliz", "fertilis", "plant food", "کھاد"),
}

# Common active ingredients by product type (Pakistan + the sample bottles).
# Used only when the label words do not settle the type.
INGREDIENT_TYPES: dict[str, tuple[str, ...]] = {
    "fungicide": ("mancozeb", "metalaxyl", "sulfur", "sulphur", "propiconazole", "tebuconazole",
                  "azoxystrobin", "difenoconazole", "carbendazim", "chlorothalonil", "tricyclazole",
                  "hexaconazole", "trifloxystrobin", "thiophanate", "copper oxychloride",
                  "copper hydroxide", "fosetyl", "cymoxanil", "isoprothiolane", "validamycin"),
    "insecticide": ("imidacloprid", "cyfluthrin", "malathion", "chlorpyrifos", "cypermethrin",
                    "cyhalothrin", "bifenthrin", "emamectin", "acetamiprid", "fipronil", "cartap",
                    "thiamethoxam", "chlorantraniliprole", "lufenuron", "permethrin", "carbaryl",
                    "dimethoate", "profenofos", "spinosad", "abamectin"),
    "herbicide": ("glyphosate", "sethoxydim", "2,4-d", "pendimethalin", "atrazine", "paraquat",
                  "metsulfuron", "bispyribac", "clodinafop", "butachlor", "pretilachlor",
                  "fenoxaprop", "bromoxynil", "mcpa", "dicamba", "s-metolachlor", "glufosinate"),
    "fertilizer": ("urea", "diammonium phosphate", "potassium sulphate", "zinc sulphate",
                   "ammonium nitrate", "humic acid"),
}

# A strength or amount printed with an ingredient: "64%", "250 g/L", "8 % w/w", "500ml".
STRENGTH_RE = re.compile(
    r"\(?\s*\d+(?:[.,]\d+)?\s*(?:%|percent|g\s*/\s*(?:l|kg)|gm?\b|mg\b|ml\b|kg\b|l\b|litre|liter|ppm)"
    r"(?:\s*(?:w/w|w/v|ww|wv))?\s*\)?",
    re.IGNORECASE,
)
URDU_RE = re.compile(r"[؀-ۿ]")  # Arabic/Urdu script letters
EMPTY = {"", "null", "none", "n/a", "na", "unknown", "not visible", "-"}

SYSTEM_PROMPT = (
    "You read pesticide and fertilizer labels for farmers in Pakistan. You only copy what is printed. "
    "Never guess, complete, translate, correct the spelling of, or invent any text. "
    "Never give a dose, rate or quantity."
)

PROMPT = """Look at this product bottle or packet photo and copy from the label:

- product_name: the brand/trade name exactly as printed (same spelling, same script: Urdu stays Urdu,
  English stays English). null if you cannot read it clearly.
- product_name_urdu: the product name in Urdu script exactly as printed, if the label also prints it in Urdu.
  null if there is no Urdu-script name on the label.
- product_name_roman: the same product name written in Roman Urdu (Latin letters, the way a Pakistani farmer
  would say it), e.g. "تھنکر" -> "Thinker". Only transliterate a name that is printed on the label; never make
  up a name. null if no product name is readable.
- active_ingredient: the active ingredient NAMES exactly as printed (e.g. "Metalaxyl + Mancozeb").
  Leave out percentages, grams per litre and any other amounts. null if not visible.
- type_words_seen: words copied exactly from the label that say what kind of product it is
  (e.g. "Fungicide", "Insect Killer", "Weed Killer", "فنجی سائیڈ"). Empty list if none are printed.
- product_type: fungicide, insecticide, herbicide, fertilizer, or unknown if you are not sure.
- label_readable: true only if you can clearly read the product name or the active ingredient.
  false for a blurry, dark, cut-off or turned-away label, or if this is not a product label.

Do not include any dose, rate or quantity anywhere."""


class _GeminiLabel(BaseModel):
    """What Gemini returns (schema sent to Gemini)."""

    product_name: Optional[str] = None
    product_name_urdu: Optional[str] = None
    product_name_roman: Optional[str] = None
    active_ingredient: Optional[str] = None
    type_words_seen: list[str] = Field(default_factory=list)
    product_type: ProductType = "unknown"
    label_readable: bool = False


# ------------------------------------------------------------------ plain-code helpers


def clean_text(text: Optional[str]) -> Optional[str]:
    """Trim; turn empty / 'null' / 'unknown' strings into None. Does NOT change the letters."""
    if text is None:
        return None
    text = " ".join(str(text).split())
    return None if text.lower() in EMPTY else text


def strip_strengths(ingredient: Optional[str]) -> Optional[str]:
    """Remove printed strengths ("64%", "250 g/L") so no chemical amount is ever passed on."""
    ingredient = clean_text(ingredient)
    if ingredient is None:
        return None
    out = STRENGTH_RE.sub(" ", ingredient)
    out = re.sub(r"\s+,", ",", out)
    out = re.sub(r"\s*([+&])\s*", r" \1 ", out)
    out = re.sub(r"\s{2,}", " ", out).strip(" +,&/")
    return clean_text(out)


def types_in(text: str, table: dict[str, tuple[str, ...]]) -> set[str]:
    """Product types whose keywords appear in text."""
    low = text.lower()
    return {ptype for ptype, words in table.items() if any(w in low for w in words)}


def decide_type(type_words: list[str], ingredient: Optional[str], gemini_type: str,
                readable: bool) -> tuple[str, str, list[str]]:
    """Plain-code product type: (product_type, type_source, warnings)."""
    warnings: list[str] = []
    if not readable:
        return "unknown", "none", warnings
    from_words = types_in(" | ".join(type_words), TYPE_WORDS)
    from_ingr = types_in(ingredient or "", INGREDIENT_TYPES)
    if len(from_words) > 1:
        warnings.append(f"Label says more than one product type ({', '.join(sorted(from_words))}); "
                        "treated as unknown.")
        return "unknown", "none", warnings
    if from_words:
        ptype = from_words.pop()
        if from_ingr and ptype not in from_ingr:
            warnings.append(f"Label words say {ptype} but the ingredients look like "
                            f"{', '.join(sorted(from_ingr))}; label words used.")
        return ptype, "label_words", warnings
    if len(from_ingr) == 1:
        return from_ingr.pop(), "ingredient", warnings
    if len(from_ingr) > 1:
        warnings.append(f"Ingredients belong to more than one type ({', '.join(sorted(from_ingr))}); "
                        "treated as unknown.")
        return "unknown", "none", warnings
    if gemini_type in TYPES:
        warnings.append("Product type is Gemini's guess; no type word or known ingredient on the label.")
        return gemini_type, "gemini", warnings
    return "unknown", "none", warnings


def from_gemini(answer: _GeminiLabel) -> BottleInfo:
    """Turn Gemini's raw reading into a BottleInfo (plain-code checks applied)."""
    name = clean_text(answer.product_name)
    urdu = clean_text(answer.product_name_urdu)
    if urdu and not URDU_RE.search(urdu):  # not Urdu script -> not an Urdu name
        urdu = None
    name = name or urdu
    roman = clean_text(answer.product_name_roman)
    if roman and (name is None or URDU_RE.search(roman)):
        roman = None  # no printed name to transliterate, or it is not in Latin letters
    if roman is None and name and not URDU_RE.search(name):
        roman = name  # an English/Latin name is already readable as Roman Urdu
    ingredient = strip_strengths(answer.active_ingredient)
    words = [w for w in (clean_text(x) for x in answer.type_words_seen) if w]
    readable = bool(answer.label_readable) and (name is not None or ingredient is not None)
    ptype, source, warnings = decide_type(words, ingredient, answer.product_type, readable)
    if answer.label_readable and not readable:
        warnings.append("Gemini said readable but copied no name or ingredient; marked unreadable.")
    return BottleInfo(product_name=name, product_name_urdu=urdu, product_name_roman=roman,
                      active_ingredient=ingredient, product_type=ptype,
                      label_readable=readable, type_words_seen=words, type_source=source,
                      warnings=warnings)


def _jpeg_bytes(image_path: str | Path) -> bytes:
    """Photo as JPEG bytes, longest side at most GEMINI_MAX_SIDE."""
    with Image.open(image_path) as img:
        img = ImageOps.exif_transpose(img).convert("RGB")
        img.thumbnail((GEMINI_MAX_SIDE, GEMINI_MAX_SIDE))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=90)
        return buf.getvalue()


# ------------------------------------------------------------------ main entry


def read_bottle(image_path: str | Path) -> BottleInfo:
    """Read the bottle label in image_path. Never raises.

    On a bad photo or a Gemini failure returns label_readable=False,
    product_type='unknown' and error set, so the spray check asks for a
    clearer bottle photo and the caller adds a warning.
    """
    try:
        parts = [gemini.image_part(_jpeg_bytes(image_path)), PROMPT]
    except Exception as exc:  # noqa: BLE001
        msg = f"could not read photo: {type(exc).__name__}: {exc}"
        return BottleInfo(error=msg, warnings=[f"FALLBACK: bottle not read ({msg})."])
    answer = gemini.ask_json(parts, _GeminiLabel, system=SYSTEM_PROMPT)
    if answer is None:
        msg = f"Gemini unavailable: {gemini.last_error or 'no answer'}"
        return BottleInfo(error=msg, warnings=[f"FALLBACK: bottle label not read ({msg})."])
    return from_gemini(answer)
