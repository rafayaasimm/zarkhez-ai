"""Spray check: is this bottle the right TYPE of product for the problem?

Plain Python, no Gemini (CLAUDE.md section 5.7 and the spray rules in section 6).
The rule table lives in spray_rules.json next to this file.

Order of the rules:
1. healthy leaf                         -> not_needed (whatever the bottle is)
2. problem not in the table (unknown,
   not_a_leaf, other_crop, ...)         -> ask_officer
3. sick, but no bottle photo            -> need_bottle
4. sick, bottle label type unknown      -> need_bottle (ask for a clearer label photo)
5. bottle type == needed type           -> match
6. otherwise                            -> wrong_type (the farmer must not spray it)

Safety: this module only names product TYPES. It never gives a dose or quantity.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Optional

from backend.schemas import SprayResult

RULES_PATH = Path(__file__).with_name("spray_rules.json")
NO_BOTTLE = {None, "", "none", "no_bottle"}


def _a(word: str) -> str:
    """'a fungicide' / 'an insecticide' (plain English for the reason text)."""
    word = word.replace("_", " ")
    return f"an {word}" if word[:1] in "aeiou" else f"a {word}"


@lru_cache(maxsize=1)
def load_rules(path: str | Path = RULES_PATH) -> dict:
    """The rule table from spray_rules.json (cached)."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def check_spray(category: Optional[str], product_type: Optional[str] = None) -> SprayResult:
    """Decide the spray verdict from the problem category and the bottle's product type.

    category: problem category, e.g. LeafResult.category (fungal_disease, healthy,
        not_a_leaf, other_crop, unknown) or insect_pest / weed / nutrient_deficiency.
    product_type: BottleInfo.product_type (fungicide, insecticide, herbicide,
        fertilizer, unknown), or None when the farmer sent no bottle photo.
    Never raises.
    """
    rules = load_rules()
    needs: dict[str, str] = rules["needs"]
    cat = (category or "unknown").strip().lower()
    ptype = None if product_type is None else str(product_type).strip().lower()
    has_bottle = ptype not in NO_BOTTLE

    def result(verdict, reason, needed=None, officer=True):
        return SprayResult(verdict=verdict, reason_en=reason, category=cat,
                           product_type=ptype if has_bottle else None,
                           needed_type=needed, officer_line=officer)

    needed = needs.get(cat)
    if needed == "none":
        return result("not_needed", "The leaf looks healthy, so no spray is needed now.", officer=False)
    if needed is None:
        return result("ask_officer", f"The problem is not clear ({cat}), so we cannot say which type of "
                      "spray fits. Show the plant to your agriculture officer before spraying anything.")
    if not has_bottle:
        return result("need_bottle", f"This looks like {_a(cat)}, which needs {_a(needed)}. "
                      "Send a photo of the bottle label so we can check it is the right type.", needed)
    if ptype not in rules["product_types"]:
        return result("need_bottle", "We could not read the type of product on the bottle. "
                      f"Send a clearer photo of the label; the problem needs {_a(needed)}.", needed)
    if ptype == needed:
        return result("match", f"The bottle is {_a(ptype)}, which is the right type for "
                      f"{_a(cat)}. Follow the label and confirm with your agriculture officer.",
                      needed)
    return result("wrong_type", f"Do not spray this bottle: it is {_a(ptype)}, but "
                  f"{_a(cat)} needs {_a(needed)}. Confirm with your agriculture officer.", needed)
