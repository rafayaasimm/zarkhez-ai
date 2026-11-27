"""Tests for backend/tools/reply.py (safety check, facts, regenerate/template) and voice.py.

No real Gemini or edge-tts calls: both are replaced with fakes.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from backend import gemini
from backend.schemas import LeafResult, SprayResult, SprayWindow, WaterResult
from backend.tools import reply, voice
from backend.tools.reply import template_reply

TODAY = "2026-11-27"  # a Friday

# ------------------------------------------------------------------ dose detection


@pytest.mark.parametrize("text", [
    "200 ml per acre", "spray 250ml", "mix 2.5 litres", "use 5 l", "add 30 g", "1.5 kg", "100 gm",
    "2 tablespoons", "one teaspoon", "half a packet", "two packets", "3 sachets", "10 cc", "5 drops",
    "2 bottles per acre", "250g/L", "ek chamach", "teen packet",
    "۲۵۰ ملی لیٹر", "250 ملی لیٹر", "ایک چمچ", "دو پیکٹ", "آدھا لیٹر", "5 گرام", "2 کلو", "۳ بوتلیں",
    "ڈیڑھ کلو گرام", "10 سی سی", "٢ لیٹر",
])
def test_doses_are_found(text):
    assert reply.find_doses(text), text


@pytest.mark.parametrize("text", [
    "do not spray this bottle", "8 بجے", "کل صبح 8 بجے سپرے کریں", "5 ملی میٹر بارش", "15 کلو میٹر فی گھنٹہ",
    "10 km/h wind", "in the next 3 days", "water within 2 days", "ایک بوتل", "یہ بوتل فنگسائیڈ ہے",
    "a bottle of fungicide", "tomorrow at 8 am", "اگلے دو دن",
])
def test_harmless_numbers_are_not_doses(text):
    assert reply.find_doses(text) == [], text


def test_count_sentences():
    assert reply.count_sentences("ایک۔ دو۔ تین۔") == 3
    assert reply.count_sentences("One. Two? Three! Four") == 4
    assert reply.count_sentences("") == 0
    assert reply.count_sentences("آج پانی نہ لگائیں، بارش ہو گی۔") == 1


# ------------------------------------------------------------------ check_reply

OK_UR = "پتے پر پیلی کنگی لگ رہی ہے، یہ بوتل صحیح ہے۔ لیبل پر عمل کریں اور زرعی افسر سے تصدیق کریں۔"
OK_EN = "The leaf shows yellow rust and this bottle is right. Follow the label and confirm with your agriculture officer."


def test_check_passes_good_reply():
    assert reply.check_reply(OK_UR, OK_EN, {"spray_involved": True}) == []


def test_check_rejects_dose_in_urdu_and_english():
    p = reply.check_reply(OK_UR + " 200 ملی لیٹر", OK_EN.replace("right.", "right, use 2 tablespoons."),
                          {"spray_involved": True})
    assert any("Urdu text gives a chemical amount" in x for x in p)
    assert any("English text gives a chemical amount" in x for x in p)


def test_check_rejects_too_many_sentences():
    p = reply.check_reply("ایک۔ دو۔ تین۔ چار۔", "One. Two. Three. Four.", {})
    assert sum("sentences" in x for x in p) == 2


def test_check_needs_officer_line_when_spray_involved():
    p = reply.check_reply("پتے پر کنگی ہے۔", "The leaf has rust.", {"spray_involved": True})
    assert any("زرعی افسر" in x for x in p) and any("English must say to confirm" in x for x in p)
    assert reply.check_reply("پتے پر کنگی ہے۔", "The leaf has rust.", {"spray_involved": False}) == []


def test_check_needs_not_sure_when_leaf_not_sure():
    facts = {"leaf_verdict": "not_sure"}
    assert reply.check_reply("پتے پر پیلی کنگی ہے۔", "The leaf has yellow rust.", facts)
    assert reply.check_reply("مجھے یقین نہیں کہ کون سی بیماری ہے۔", "I am not sure what it is.", facts) == []


def test_check_wrong_type_must_say_do_not_spray():
    facts = {"spray_verdict": "wrong_type"}
    assert reply.check_reply("یہ بوتل غلط ہے۔", "This bottle is wrong.", facts)
    assert reply.check_reply("یہ سپرے نہ کریں۔", "Do not spray it.", facts) == []


def test_check_rejects_hindi_or_roman_urdu():
    assert any("Urdu script" in x for x in reply.check_reply("ये बोतल ठीक नहीं है।", "Not ok.", {}))
    assert any("Urdu script" in x for x in reply.check_reply("Yeh bottle theek nahi hai.", "Not ok.", {}))
    assert any("empty" in x for x in reply.check_reply("", "x", {}))


# ------------------------------------------------------------------ facts and template

def _water(decision="wait", first_rain="2026-11-28", ok=True, start="2026-11-29T08:00"):
    return WaterResult(decision=decision, reason_en="r", crop="wheat", stage="tillering", first_rain_day=first_rain,
                       spray_window=SprayWindow(ok=ok, start=start if ok else None, reason_en="w"))


def _leaf(verdict, label="Wheat___Yellow_Rust", category="fungal_disease"):
    return LeafResult(verdict=verdict, label=label, category=category, model_score=0.9)


def _spray(verdict, ptype=None, needed="fungicide", officer=True):
    return SprayResult(verdict=verdict, reason_en="r", product_type=ptype, needed_type=needed, officer_line=officer)


SCENARIOS = {
    "wrong_spray_rain": dict(water=_water("wait"), leaf=_leaf("confident"), spray=_spray("wrong_type", "insecticide")),
    "healthy_dry": dict(water=_water("water_within_2_days", None), leaf=_leaf("healthy", "Wheat___Healthy", "healthy"),
                        spray=_spray("not_needed", None, None, officer=False)),
    "not_sure": dict(water=None, leaf=_leaf("not_sure", "Rice___Brown_Spot", "unknown"),
                     spray=_spray("ask_officer", None, None), crop="rice"),
    "retake": dict(leaf=_leaf("retake", "none", "not_a_leaf"), spray=_spray("ask_officer", None, None)),
    "match": dict(water=_water("no_water_needed", None), leaf=_leaf("confident"), spray=_spray("match", "fungicide")),
    "need_bottle": dict(leaf=_leaf("confident"), spray=_spray("need_bottle", None)),
    "nothing": dict(),
}


@pytest.mark.parametrize("name", SCENARIOS)
def test_template_always_passes_the_safety_check(name):
    facts = reply.prepare_facts({"crop": "wheat", "today": TODAY, **SCENARIOS[name]})
    urdu, english = reply.template_reply(facts)
    assert reply.check_reply(urdu, english, facts) == [], (urdu, english)


def test_facts_decide_officer_and_not_sure():
    wrong = reply.prepare_facts({"today": TODAY, "crop": "wheat", **SCENARIOS["wrong_spray_rain"]})
    assert wrong["spray_involved"] and wrong["spray_verdict"] == "wrong_type"
    healthy = reply.prepare_facts({"today": TODAY, "crop": "wheat", **SCENARIOS["healthy_dry"]})
    assert not healthy["spray_involved"]
    unsure = reply.prepare_facts({"today": TODAY, **SCENARIOS["not_sure"]})
    assert unsure["leaf_verdict"] == "not_sure" and "یقین نہیں" in unsure["points"][0]["urdu"]


def test_dates_become_words():
    facts = reply.prepare_facts({"today": TODAY, "crop": "wheat", **SCENARIOS["wrong_spray_rain"]})
    assert facts["points"][1]["urdu"].startswith("کل سے بارش")
    match = reply.prepare_facts({"today": TODAY, "crop": "wheat", **SCENARIOS["match"]})
    assert "پرسوں صبح 8 بجے" in match["points"][0]["urdu"]
    assert "the day after tomorrow at 8 am" in match["points"][0]["english"]
    assert reply.time_words("2026-12-01T14:00", reply._today(TODAY)) == ("منگل کو دوپہر 2 بجے", "on Tuesday at 2 pm")


# ------------------------------------------------------------------ write_reply with a fake Gemini


def fake_gemini(monkeypatch, answers):
    """Each call returns the next answer (dict -> reply model, None -> Gemini failed)."""
    calls = []

    def fake_ask_json(parts, schema_model, **kw):
        calls.append(parts)
        a = answers[len(calls) - 1]
        if a is None:
            gemini.last_error = "ServerError: 503 overloaded"
            return None
        return schema_model(**a)

    monkeypatch.setattr(gemini, "ask_json", fake_ask_json)
    return calls


FACTS = {"today": TODAY, "crop": "wheat", **SCENARIOS["wrong_spray_rain"]}
GOOD = {"urdu": "پتے پر پیلی کنگی ہے، یہ بوتل کیڑے مار دوا ہے اس لیے سپرے نہ کریں۔ کل سے بارش ہو گی، پانی نہ لگائیں۔ "
                "لیبل پر عمل کریں اور زرعی افسر سے تصدیق کریں۔",
        "english": "The leaf has yellow rust and this bottle is an insecticide, so do not spray it. Rain comes "
                   "tomorrow, so do not water. Follow the label and confirm with your agriculture officer."}
DOSE = {"urdu": GOOD["urdu"] + " فنگسائیڈ 200 ملی لیٹر فی ایکڑ ڈالیں۔", "english": GOOD["english"]}


def test_good_first_answer_is_used(monkeypatch):
    calls = fake_gemini(monkeypatch, [GOOD])
    r = reply.write_reply(FACTS)
    assert r.source == "gemini" and r.urdu == GOOD["urdu"] and len(calls) == 1 and not r.warnings


def test_dose_is_rejected_and_regenerated_once(monkeypatch):
    calls = fake_gemini(monkeypatch, [DOSE, GOOD])
    r = reply.write_reply(FACTS)
    assert r.source == "gemini_retry" and len(calls) == 2
    assert "chemical amount" in calls[1][0]  # Gemini is told what was wrong
    assert r.problems and r.warnings


def test_two_bad_answers_give_the_template(monkeypatch):
    calls = fake_gemini(monkeypatch, [DOSE, DOSE])
    r = reply.write_reply(FACTS)
    assert r.source == "template" and len(calls) == 2
    assert r.urdu == reply.template_reply(FACTS)[0]
    assert "FALLBACK" in r.warnings[0] and not reply.find_doses(r.urdu)


def test_gemini_down_gives_the_template(monkeypatch):
    calls = fake_gemini(monkeypatch, [None])
    r = reply.write_reply(FACTS)
    assert r.source == "template" and len(calls) == 1 and "503" in r.error and "FALLBACK" in r.warnings[0]


def test_missing_not_sure_is_regenerated(monkeypatch):
    facts = {"today": TODAY, **SCENARIOS["not_sure"]}
    sure = {"urdu": "پتے پر بھورے دھبے ہیں۔ زرعی افسر سے پوچھیں۔", "english": "Brown spot. Ask your agriculture officer."}
    fake_gemini(monkeypatch, [sure, sure])
    r = reply.write_reply(facts)
    assert r.source == "template" and "یقین نہیں" in r.urdu and "not sure" in r.english


def test_bad_facts_do_not_crash(monkeypatch):
    r = reply.write_reply({"today": "not a date"})
    assert r.source == "template" and r.error


# ------------------------------------------------------------------ voice with a fake edge-tts


def test_speak_uses_uzma_then_asad(monkeypatch, tmp_path):
    monkeypatch.setattr(voice, "FILES_DIR", tmp_path)
    used = []

    async def fake_save(text, v, out: Path):
        used.append(v)
        if v == "ur-PK-UzmaNeural":
            raise RuntimeError("no audio received")
        out.write_bytes(b"ID3fake")

    monkeypatch.setattr(voice, "_save", fake_save)
    r = voice.speak_detail("سلام", "run_1")
    assert used == ["ur-PK-UzmaNeural", "ur-PK-UzmaNeural", "ur-PK-AsadNeural"]
    assert r.voice == "ur-PK-AsadNeural" and Path(r.path) == tmp_path / "run_1" / "reply.mp3"
    assert "FALLBACK" in r.warnings[0]


def test_speak_total_failure_and_bad_input(monkeypatch, tmp_path):
    monkeypatch.setattr(voice, "FILES_DIR", tmp_path)

    async def fail(text, v, out):
        raise RuntimeError("offline")

    monkeypatch.setattr(voice, "_save", fail)
    assert voice.speak("سلام", "run_2") is None
    assert voice.speak_detail("سلام", "../evil").error.startswith("bad run_id")
    assert voice.speak_detail("  ", "run_3").error == "no text to speak"


def test_check_needs_follow_the_label_when_spray_involved():
    p = reply.check_reply("اپنے زرعی افسر سے مشورہ کریں۔", "Ask your agriculture officer.", {"spray_involved": True})
    assert any("follow the label" in x for x in p)


def test_no_water_reply_does_not_claim_soil_moisture():
    """The app does not measure soil moisture, so the reply must say the crop needs little water."""
    urdu, english = template_reply({"water": {"decision": "no_water_needed"}, "crop": "wheat"})
    assert "soil" not in english.lower()
    assert "زمین" not in urdu
    assert "crop needs little water" in english
