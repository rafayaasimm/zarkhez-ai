"""Tests for backend/tools/disease.py.

The label maths tests need no model. The real prediction test runs the model
on one real leaf photo from data/samples or data/eval and is skipped (with a
clear reason) only if no photo is available yet.
"""

from __future__ import annotations

import csv
from pathlib import Path

import pytest

from backend import config
from backend.tools import disease

ALL_LABELS = [
    "Corn___Common_Rust", "Corn___Gray_Leaf_Spot", "Corn___Healthy", "Invalid",
    "Potato___Early_Blight", "Potato___Healthy", "Potato___Late_Blight",
    "Rice___Brown_Spot", "Rice___Healthy", "Rice___Leaf_Blast",
    "Wheat___Brown_Rust", "Wheat___Healthy", "Wheat___Yellow_Rust",
]


def make_scores(**overrides: float) -> dict[str, float]:
    """A softmax over all 13 labels: given values, the rest share what is left."""
    rest = [lab for lab in ALL_LABELS if lab not in overrides]
    left = (1.0 - sum(overrides.values())) / len(rest)
    return {lab: overrides.get(lab, left) for lab in ALL_LABELS}


# ---------------------------------------------------------------- label mapping


@pytest.mark.parametrize(
    "label, crop, category",
    [
        ("Wheat___Yellow_Rust", "wheat", "fungal_disease"),
        ("Wheat___Brown_Rust", "wheat", "fungal_disease"),
        ("Wheat___Healthy", "wheat", "healthy"),
        ("Rice___Brown_Spot", "rice", "fungal_disease"),
        ("Rice___Leaf_Blast", "rice", "fungal_disease"),
        ("Rice___Healthy", "rice", "healthy"),
        ("Invalid", "none", "not_a_leaf"),
        ("Corn___Common_Rust", "corn", "other_crop"),
        ("Corn___Healthy", "corn", "other_crop"),
        ("Potato___Late_Blight", "potato", "other_crop"),
        ("Rice___Hispa", "rice", "unknown"),
    ],
)
def test_label_mapping(label, crop, category):
    assert disease.parse_label(label)[0] == crop
    assert disease.category_for(label) == category


def test_real_model_labels_are_all_mapped():
    """Every label in the model's own config maps to a known category (no 'unknown')."""
    import json

    cfg = json.loads((config.DISEASE_MODEL_DIR / "config.json").read_text())
    labels = list(cfg["id2label"].values())
    assert sorted(labels) == sorted(ALL_LABELS)
    assert all(disease.category_for(lab) != "unknown" for lab in labels)


# ---------------------------------------------------------------- crop restriction maths


def test_restrict_renormalises_over_crop_classes():
    scores = make_scores(Wheat___Yellow_Rust=0.2, Wheat___Brown_Rust=0.1, Wheat___Healthy=0.1, Corn___Common_Rust=0.5)
    label, score = disease.restrict_to_crop(scores, "wheat")
    assert label == "Wheat___Yellow_Rust"
    assert score == pytest.approx(0.2 / 0.4)


def test_restrict_rescues_cross_crop_confusion():
    """Model says corn rust, farmer grows wheat: in-crop answer is the best wheat class."""
    scores = make_scores(Corn___Common_Rust=0.7, Wheat___Brown_Rust=0.2, Wheat___Yellow_Rust=0.05, Wheat___Healthy=0.01)
    pred = disease.build_prediction(scores, "wheat")
    assert pred.top_label == "Corn___Common_Rust"
    assert pred.category == "other_crop"
    assert pred.crop_of_top == "corn"
    assert pred.in_crop_label == "Wheat___Brown_Rust"
    assert pred.in_crop_score == pytest.approx(0.2 / 0.26, abs=1e-5)


def test_restrict_for_rice_ignores_wheat():
    scores = make_scores(Wheat___Healthy=0.6, Rice___Leaf_Blast=0.1, Rice___Brown_Spot=0.05, Rice___Healthy=0.05)
    label, score = disease.restrict_to_crop(scores, "rice")
    assert label == "Rice___Leaf_Blast"
    assert score == pytest.approx(0.5)


def test_restrict_unknown_crop_falls_back_to_top():
    scores = make_scores(Rice___Healthy=0.9)
    assert disease.restrict_to_crop(scores, None) == ("Rice___Healthy", pytest.approx(0.9))


def test_build_prediction_top3_and_sum():
    scores = make_scores(Wheat___Yellow_Rust=0.6, Wheat___Brown_Rust=0.25, Invalid=0.1)
    pred = disease.build_prediction(scores, "wheat")
    assert [t.label for t in pred.top3] == ["Wheat___Yellow_Rust", "Wheat___Brown_Rust", "Invalid"]
    assert sum(pred.raw_scores.values()) == pytest.approx(1.0, abs=1e-4)
    assert pred.category == "fungal_disease"
    assert pred.error is None


def test_predict_bad_file_returns_flagged_fallback(tmp_path):
    bad = tmp_path / "not_an_image.jpg"
    bad.write_text("hello")
    pred = disease.predict(bad, "wheat")
    assert pred.category == "unknown"
    assert pred.error


# ---------------------------------------------------------------- real prediction


def find_real_leaf() -> tuple[Path, str] | None:
    """First wheat/rice leaf photo listed in data/eval/manifest.csv or data/samples."""
    root = config.ROOT_DIR / "data"
    manifest = root / "eval" / "manifest.csv"
    if manifest.exists():
        with manifest.open(newline="", encoding="utf-8-sig") as fh:
            for row in csv.DictReader(fh):
                path = root / "eval" / row["path"]
                if row["true_label"].startswith(("Wheat", "Rice")) and path.exists():
                    return path, row["crop"]
    for path in sorted((root / "samples").rglob("*")):
        name = path.name.lower()
        if path.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp") and ("leaf" in name or "rust" in name or "blast" in name):
            return path, "rice" if "rice" in name else "wheat"
    return None


def test_real_prediction_on_sample_image():
    found = find_real_leaf()
    if found is None:
        pytest.skip("No real wheat/rice leaf photo in data/eval or data/samples yet")
    path, crop = found
    pred = disease.predict(path, crop)
    print(f"\n{path.name} ({crop}): {pred.model_dump(exclude={'raw_scores'})}")
    assert pred.error is None
    assert len(pred.raw_scores) == 13
    assert sum(pred.raw_scores.values()) == pytest.approx(1.0, abs=1e-3)
    assert pred.in_crop_label.lower().startswith(crop)
    pred_tta = disease.predict(path, crop, tta=True)
    assert pred_tta.tta and pred_tta.error is None
