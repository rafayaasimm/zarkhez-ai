"""Tests for backend/tools/spray.py (every verdict) and backend/tools/bottle.py.

No real Gemini calls: read_bottle is tested with a fake gemini.ask_json.
"""

from __future__ import annotations

import pytest
from PIL import Image

from backend import gemini
from backend.tools import bottle, spray


# ------------------------------------------------------------------ check_spray: every verdict


def test_match_fungal_disease_with_fungicide():
    r = spray.check_spray("fungal_disease", "fungicide")
    assert r.verdict == "match"
    assert r.needed_type == "fungicide" and r.officer_line
    assert "agriculture officer" in r.reason_en


@pytest.mark.parametrize("ptype", ["insecticide", "herbicide", "fertilizer"])
def test_wrong_type_for_fungal_disease(ptype):
    r = spray.check_spray("fungal_disease", ptype)
    assert r.verdict == "wrong_type"
    assert r.needed_type == "fungicide" and r.product_type == ptype
    assert "Do not spray" in r.reason_en


@pytest.mark.parametrize("cat,ptype", [("insect_pest", "insecticide"), ("weed", "herbicide"),
                                       ("nutrient_deficiency", "fertilizer")])
def test_match_for_other_problems_in_table(cat, ptype):
    assert spray.check_spray(cat, ptype).verdict == "match"


def test_wrong_type_insect_pest_with_fungicide():
    r = spray.check_spray("insect_pest", "fungicide")
    assert r.verdict == "wrong_type" and r.needed_type == "insecticide"


@pytest.mark.parametrize("ptype", [None, "fungicide", "insecticide", "unknown"])
def test_not_needed_when_healthy_whatever_the_bottle(ptype):
    r = spray.check_spray("healthy", ptype)
    assert r.verdict == "not_needed"
    assert r.needed_type is None and not r.officer_line


@pytest.mark.parametrize("ptype", [None, "", "none"])
def test_need_bottle_when_sick_and_no_bottle(ptype):
    r = spray.check_spray("fungal_disease", ptype)
    assert r.verdict == "need_bottle"
    assert r.product_type is None and r.needed_type == "fungicide"


def test_need_bottle_when_label_type_unknown():
    r = spray.check_spray("fungal_disease", "unknown")
    assert r.verdict == "need_bottle"
    assert "clearer photo" in r.reason_en


@pytest.mark.parametrize("cat", ["unknown", "not_a_leaf", "other_crop", None, "something_else"])
@pytest.mark.parametrize("ptype", [None, "fungicide"])
def test_ask_officer_when_problem_unknown(cat, ptype):
    r = spray.check_spray(cat, ptype)
    assert r.verdict == "ask_officer"
    assert r.needed_type is None and r.officer_line


def test_input_case_and_spaces_ignored():
    assert spray.check_spray(" Fungal_Disease ", "FUNGICIDE").verdict == "match"


def test_rules_file_matches_section_6():
    needs = spray.load_rules()["needs"]
    assert needs == {"fungal_disease": "fungicide", "insect_pest": "insecticide", "weed": "herbicide",
                     "nutrient_deficiency": "fertilizer", "healthy": "none"}


def test_no_dose_or_quantity_in_any_reason():
    import re
    cats = ["fungal_disease", "insect_pest", "weed", "nutrient_deficiency", "healthy", "unknown"]
    types = [None, "fungicide", "insecticide", "herbicide", "fertilizer", "unknown"]
    for c in cats:
        for t in types:
            assert not re.search(r"\d", spray.check_spray(c, t).reason_en)


# ------------------------------------------------------------------ bottle plain-code helpers


def test_strip_strengths_removes_amounts_keeps_names():
    assert bottle.strip_strengths("Metalaxyl 8% + Mancozeb 64% WP") == "Metalaxyl + Mancozeb WP"
    assert bottle.strip_strengths("Imidacloprid 0.147% w/w, beta-Cyfluthrin 0.029%") == \
        "Imidacloprid, beta-Cyfluthrin"
    assert bottle.strip_strengths("Glyphosate 360 g/L") == "Glyphosate"
    assert bottle.strip_strengths("2,4-D Amine") == "2,4-D Amine"  # digits in a name stay
    assert bottle.strip_strengths("null") is None


def test_clean_text_keeps_letters_exactly():
    assert bottle.clean_text("  Thinker   ") == "Thinker"
    assert bottle.clean_text("تھنکر") == "تھنکر"
    assert bottle.clean_text("Not visible") is None


def test_type_from_label_words_beats_gemini_guess():
    ptype, src, _ = bottle.decide_type(["Fungicide"], None, "insecticide", True)
    assert (ptype, src) == ("fungicide", "label_words")


def test_type_from_urdu_label_words():
    assert bottle.decide_type(["فنجی سائیڈ"], None, "unknown", True)[0] == "fungicide"


def test_type_from_ingredient_when_no_words():
    ptype, src, _ = bottle.decide_type([], "Metalaxyl + Mancozeb", "unknown", True)
    assert (ptype, src) == ("fungicide", "ingredient")
    assert bottle.decide_type([], "Sethoxydim", "unknown", True)[0] == "herbicide"


def test_type_falls_back_to_gemini_with_warning():
    ptype, src, warns = bottle.decide_type([], "Mystery-ol", "fungicide", True)
    assert (ptype, src) == ("fungicide", "gemini") and warns


def test_two_types_on_label_is_unknown():
    ptype, _, warns = bottle.decide_type(["Insecticide", "Fungicide"], None, "fungicide", True)
    assert ptype == "unknown" and warns


def test_unreadable_label_is_unknown_type():
    assert bottle.decide_type(["Fungicide"], "Mancozeb", "fungicide", False)[0] == "unknown"


# ------------------------------------------------------------------ read_bottle with a fake Gemini


@pytest.fixture
def photo(tmp_path):
    p = tmp_path / "bottle.jpg"
    Image.new("RGB", (64, 64), (200, 200, 200)).save(p)
    return str(p)


def fake_answer(monkeypatch, answer, error=None):
    def fake_ask_json(parts, schema_model, **kw):
        gemini.last_error = error
        return None if answer is None else schema_model(**answer)
    monkeypatch.setattr(gemini, "ask_json", fake_ask_json)


def test_read_bottle_copies_name_and_decides_type(monkeypatch, photo):
    fake_answer(monkeypatch, {"product_name": "Thinker", "active_ingredient": "Metalaxyl 8% + Mancozeb 64%",
                              "type_words_seen": ["Fungicide"], "product_type": "fungicide",
                              "label_readable": True})
    info = bottle.read_bottle(photo)
    assert info.product_name == "Thinker"
    assert info.active_ingredient == "Metalaxyl + Mancozeb"
    assert info.product_type == "fungicide" and info.type_source == "label_words"
    assert info.label_readable and info.error is None


def test_read_bottle_unreadable_label(monkeypatch, photo):
    fake_answer(monkeypatch, {"product_name": None, "active_ingredient": None, "type_words_seen": [],
                              "product_type": "fungicide", "label_readable": False})
    info = bottle.read_bottle(photo)
    assert not info.label_readable and info.product_type == "unknown"
    assert info.product_name is None and info.active_ingredient is None
    assert spray.check_spray("fungal_disease", info.product_type).verdict == "need_bottle"


def test_read_bottle_readable_but_nothing_copied_is_unreadable(monkeypatch, photo):
    fake_answer(monkeypatch, {"product_name": "null", "active_ingredient": "", "type_words_seen": ["Fungicide"],
                              "product_type": "fungicide", "label_readable": True})
    info = bottle.read_bottle(photo)
    assert not info.label_readable and info.product_type == "unknown" and info.warnings


def test_read_bottle_gemini_failure_is_flagged_fallback(monkeypatch, photo):
    fake_answer(monkeypatch, None, error="ServerError: 503")
    info = bottle.read_bottle(photo)
    assert info.error and "503" in info.error
    assert info.product_type == "unknown" and not info.label_readable
    assert any("FALLBACK" in w for w in info.warnings)


def test_read_bottle_bad_photo_does_not_crash(monkeypatch, tmp_path):
    fake_answer(monkeypatch, {"label_readable": True})
    info = bottle.read_bottle(str(tmp_path / "missing.jpg"))
    assert info.error and info.product_type == "unknown"


# ------------------------------------------------------------------ Roman-Urdu product name


def test_roman_urdu_name_kept_next_to_printed_names(monkeypatch, photo):
    fake_answer(monkeypatch, {"product_name": "THINKER", "product_name_urdu": "تھنکر",
                              "product_name_roman": "Thinker", "active_ingredient": "Metalaxyl + Mancozeb",
                              "type_words_seen": [], "product_type": "fungicide", "label_readable": True})
    info = bottle.read_bottle(photo)
    assert info.product_name == "THINKER"  # printed name unchanged
    assert info.product_name_urdu == "تھنکر"
    assert info.product_name_roman == "Thinker"


def test_roman_name_from_urdu_only_label(monkeypatch, photo):
    fake_answer(monkeypatch, {"product_name": None, "product_name_urdu": "تھنکر", "product_name_roman": "Thinker",
                              "product_type": "fungicide", "label_readable": True})
    info = bottle.read_bottle(photo)
    assert info.product_name == "تھنکر" and info.product_name_roman == "Thinker" and info.label_readable


def test_roman_name_dropped_when_no_printed_name(monkeypatch, photo):
    fake_answer(monkeypatch, {"product_name": None, "product_name_urdu": None, "product_name_roman": "Thinker",
                              "active_ingredient": "Mancozeb", "label_readable": True})
    assert bottle.read_bottle(photo).product_name_roman is None  # nothing printed to transliterate


def test_roman_name_must_be_latin_letters(monkeypatch, photo):
    fake_answer(monkeypatch, {"product_name": "تھنکر", "product_name_roman": "تھنکر", "label_readable": True})
    assert bottle.read_bottle(photo).product_name_roman is None


def test_english_name_doubles_as_roman_and_fake_urdu_dropped(monkeypatch, photo):
    fake_answer(monkeypatch, {"product_name": "FungiXpert", "product_name_urdu": "FungiXpert",
                              "product_name_roman": None, "label_readable": True})
    info = bottle.read_bottle(photo)
    assert info.product_name_roman == "FungiXpert" and info.product_name_urdu is None
