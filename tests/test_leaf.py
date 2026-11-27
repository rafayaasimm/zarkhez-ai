"""Tests for backend/tools/leaf.py and backend/gemini.py.

No real Gemini calls here: gemini_check is tested with a fake ask_json.
decide_leaf is tested on every branch with fake inputs; measure() on a
synthetic image with a known yellow area.
"""

from __future__ import annotations

import numpy as np
import pytest
from PIL import Image

from backend import config, gemini
from backend.schemas import DiseasePrediction, LeafCheck
from backend.tools import leaf

WHEAT = ["Wheat___Brown_Rust", "Wheat___Healthy", "Wheat___Yellow_Rust"]


def pred(top="Wheat___Yellow_Rust", in_label=None, in_score=0.9, top_score=0.9, error=None):
    """A fake DiseasePrediction; crop and category follow from the labels."""
    from backend.tools import disease

    in_label = in_label or top
    return DiseasePrediction(
        top_label=top, top_score=top_score, crop_of_top=disease.parse_label(top)[0],
        category=disease.category_for(top), in_crop_label=in_label, in_crop_score=in_score, error=error,
    )


def check(chosen="Wheat___Yellow_Rust", is_leaf=True, photo_ok=True, error=None, hint=""):
    return LeafCheck(is_leaf=is_leaf, photo_ok=photo_ok, crop_seen="wheat", looks_sick=True,
                     chosen_label=chosen, confidence=0.8, retake_hint_en=hint, error=error)


# ------------------------------------------------------------------ decide_leaf branches


def test_confident_when_both_agree_on_disease():
    r = leaf.decide_leaf(pred(), check(), "wheat", lesion_pct=12.5)
    assert r.verdict == "confident"
    assert r.label == "Wheat___Yellow_Rust"
    assert r.category == "fungal_disease"
    assert r.lesion_pct == 12.5


def test_healthy_when_both_say_healthy():
    r = leaf.decide_leaf(pred("Wheat___Healthy"), check("Wheat___Healthy"), "wheat")
    assert r.verdict == "healthy"
    assert r.category == "healthy"


def test_retake_when_gemini_sees_no_leaf():
    r = leaf.decide_leaf(pred(), check(is_leaf=False, hint="Hold one leaf close."), "wheat")
    assert r.verdict == "retake"
    assert r.category == "not_a_leaf"
    assert "Hold one leaf close." in r.reason_en


def test_retake_when_photo_not_ok():
    r = leaf.decide_leaf(pred(), check(photo_ok=False), "wheat")
    assert r.verdict == "retake"
    assert r.label == "none"


def test_retake_when_model_says_invalid_even_without_gemini():
    p = pred("Invalid", in_label="Wheat___Healthy", in_score=0.5)
    assert leaf.decide_leaf(p, check(), "wheat").verdict == "retake"
    assert leaf.decide_leaf(p, None, "wheat").verdict == "retake"


def test_not_sure_when_model_top_is_other_crop():
    p = pred("Rice___Brown_Spot", in_label="Wheat___Brown_Rust", in_score=0.95)
    r = leaf.decide_leaf(p, check("Wheat___Brown_Rust"), "wheat")
    assert r.verdict == "not_sure"
    assert r.category == "unknown"


def test_not_sure_when_gemini_disagrees():
    r = leaf.decide_leaf(pred(), check("Wheat___Brown_Rust"), "wheat")
    assert r.verdict == "not_sure"
    assert "disagree" in r.reason_en


def test_not_sure_when_gemini_says_none():
    assert leaf.decide_leaf(pred(), check("none"), "wheat").verdict == "not_sure"


def test_not_sure_when_score_below_threshold():
    r = leaf.decide_leaf(pred(in_score=0.69), check(), "wheat", threshold=0.7)
    assert r.verdict == "not_sure"
    # exactly at the threshold counts as confident
    assert leaf.decide_leaf(pred(in_score=0.7), check(), "wheat", threshold=0.7).verdict == "confident"


def test_default_threshold_comes_from_config():
    just_below = config.DISEASE_CONFIDENCE_THRESHOLD - 0.01
    assert leaf.decide_leaf(pred(in_score=just_below), check(), "wheat").verdict == "not_sure"


def test_low_score_healthy_is_not_sure_not_healthy():
    r = leaf.decide_leaf(pred("Wheat___Healthy", in_score=0.4), check("Wheat___Healthy"), "wheat")
    assert r.verdict == "not_sure"


def test_not_sure_when_gemini_failed():
    r = leaf.decide_leaf(pred(), check(error="Gemini unavailable: 503"), "wheat")
    assert r.verdict == "not_sure"
    assert "503" in r.reason_en
    assert leaf.decide_leaf(pred(), None, "wheat").verdict == "not_sure"


def test_not_sure_when_model_failed():
    p = DiseasePrediction(top_label="unknown", top_score=0.0, error="boom")
    assert leaf.decide_leaf(p, check(), "wheat").verdict == "not_sure"


def test_gemini_failure_does_not_block_retake_on_bad_photo_flags():
    # a failed check has is_leaf=False by default; it must NOT be read as "not a leaf"
    r = leaf.decide_leaf(pred(), LeafCheck(error="timeout"), "wheat")
    assert r.verdict == "not_sure"


# ------------------------------------------------------------------ measure


def test_measure_on_synthetic_image_with_known_yellow_area(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "ROOT_DIR", tmp_path)
    # 600x400 image: white background, 400x200 green leaf with a 100x100 yellow patch INSIDE it.
    img = np.full((400, 600, 3), 255, np.uint8)
    img[100:300, 100:500] = (40, 160, 40)  # green (hue ~60 on the 0-180 scale)
    img[150:250, 200:300] = (220, 200, 30)  # yellow (hue ~27)
    path = tmp_path / "leaf.png"
    Image.fromarray(img).save(path)

    m = leaf.measure(path, "run_synth")
    assert m.error is None
    assert m.lesion_pct == pytest.approx(12.5, abs=0.5)  # 100x100 of 400x200 leaf
    assert m.leaf_pixels == pytest.approx(400 * 200, rel=0.02)
    assert m.marked_image_path.replace("\\", "/").endswith("run_synth/leaf_marked.jpg")
    marked = np.asarray(Image.open(m.marked_image_path).convert("RGB")).astype(int)
    r, g, b = marked[200, 250]
    assert r > 200 and g < 60 and b < 60  # yellow patch painted red
    r, g, b = marked[200, 400]
    assert g > r  # green area left green


def test_measure_ignores_brown_soil_and_straw_around_the_leaf(tmp_path, monkeypatch):
    """Soil and straw have the same yellow/brown hue as lesions; outside the leaf they must not count."""
    monkeypatch.setattr(config, "ROOT_DIR", tmp_path)
    img = np.zeros((400, 600, 3), np.uint8)
    img[:, :] = (150, 100, 50)  # brown soil everywhere (hue ~15, saturated)
    img[20:40, 50:550] = (200, 170, 60)  # a straw stem (yellow-brown), away from the leaf
    img[150:250, 100:500] = (40, 160, 40)  # green leaf 400x100
    for x in range(150, 450, 60):  # brown spots 10x10 inside the leaf
        img[195:205, x:x + 10] = (140, 80, 30)
    path = tmp_path / "field.png"
    Image.fromarray(img).save(path)

    green, lesion = leaf.lesion_masks(img)
    raw_pct = 100 * lesion.sum() / (green.sum() + lesion.sum())
    assert raw_pct > 80  # without the leaf region, soil makes it look ~all lesion

    m = leaf.measure(path, "run_field")
    assert m.lesion_pct == pytest.approx(100 * 5 * 100 / (400 * 100), abs=0.6)  # 5 spots of 100 px = 1.25%
    marked = np.asarray(Image.open(m.marked_image_path).convert("RGB")).astype(int)
    r, g, b = marked[350, 300]
    assert not (r > 200 and g < 60)  # soil not painted red
    r, g, b = marked[30, 300]
    assert not (r > 200 and g < 60)  # straw not painted red


def test_measure_resizes_to_600_wide(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "ROOT_DIR", tmp_path)
    img = np.zeros((300, 1200, 3), np.uint8)
    img[:, :] = (40, 160, 40)
    path = tmp_path / "wide.jpg"
    Image.fromarray(img).save(path)
    m = leaf.measure(path, "run_wide")
    assert Image.open(m.marked_image_path).size == (600, 150)
    assert m.lesion_pct == pytest.approx(0.0, abs=0.5)


def test_measure_ignores_dark_and_grey_background(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "ROOT_DIR", tmp_path)
    img = np.full((200, 600, 3), 20, np.uint8)  # near-black
    img[:, 300:] = (150, 140, 120)  # dull brownish grey, low saturation -> background
    path = tmp_path / "bg.png"
    Image.fromarray(img).save(path)
    m = leaf.measure(path, "run_bg")
    assert m.leaf_pixels == 0
    assert m.lesion_pct == 0.0


def test_measure_bad_file_returns_error(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "ROOT_DIR", tmp_path)
    bad = tmp_path / "bad.jpg"
    bad.write_text("not an image")
    m = leaf.measure(bad, "run_bad")
    assert m.error and m.lesion_pct is None


# ------------------------------------------------------------------ gemini_check (fake Gemini)


def test_candidate_labels_for_wheat():
    from tests.test_disease import ALL_LABELS

    assert leaf.candidate_labels_for("wheat", ALL_LABELS) == WHEAT + ["none"]


def test_gemini_check_parses_answer(tmp_path, monkeypatch):
    path = tmp_path / "leaf.png"
    Image.new("RGB", (50, 50), (40, 160, 40)).save(path)
    seen = {}

    def fake_ask(parts, schema, **kw):
        seen["schema"] = schema.model_json_schema()
        seen["prompt"] = parts[1]
        return schema(is_leaf=True, photo_ok=True, crop_seen="wheat", looks_sick=True,
                      chosen_label="Wheat___Yellow_Rust", confidence=1.7, retake_hint_en="")

    monkeypatch.setattr(gemini, "ask_json", fake_ask)
    c = leaf.gemini_check(path, "wheat", WHEAT + ["none"])
    assert c.error is None and c.chosen_label == "Wheat___Yellow_Rust"
    assert c.confidence == 1.0  # clamped
    assert seen["schema"]["properties"]["chosen_label"]["enum"] == WHEAT + ["none"]
    assert "dose" in leaf.SYSTEM_PROMPT and "Punjab" in leaf.SYSTEM_PROMPT
    assert "Wheat___Brown_Rust" in seen["prompt"]


def test_gemini_check_fallback_when_gemini_fails(tmp_path, monkeypatch):
    path = tmp_path / "leaf.png"
    Image.new("RGB", (50, 50), (40, 160, 40)).save(path)
    monkeypatch.setattr(gemini, "ask_json", lambda *a, **k: None)
    monkeypatch.setattr(gemini, "last_error", "ServerError: 503")
    c = leaf.gemini_check(path, "wheat", WHEAT)
    assert c.error and "503" in c.error


def test_ask_json_retries_once_then_returns_none(monkeypatch):
    calls = []

    class FakeModels:
        def generate_content(self, **kw):
            calls.append(kw["model"])
            raise RuntimeError("503 UNAVAILABLE")

    class FakeClient:
        models = FakeModels()

    monkeypatch.setattr(gemini, "get_client", lambda: FakeClient())
    monkeypatch.setattr(gemini, "RETRY_PAUSE_S", 0)
    assert gemini.ask_json(["hi"], LeafCheck) is None
    assert len(calls) == 2
    assert "503" in gemini.last_error
