"""Leaf disease classifier: wraps the Hugging Face model wambugu71/crop_leaf_diseases_vit.

The model is a small Vision Transformer (ViT-tiny) that was already trained on
corn, potato, rice and wheat leaves. We do NOT train it. This module:

1. loads the model and its own image processor once (cached),
2. runs it on a photo and turns the logits into a full softmax,
3. builds a DiseasePrediction (section 5.1 of CLAUDE.md): top label, top 3,
   crop of the top label, category, and the best label restricted to the
   farmer's crop (scores renormalised over only that crop's classes).

The label maths is in small pure functions (parse_label, category_for,
restrict_to_crop, build_prediction) so it can be unit-tested without torch.
"""

from __future__ import annotations

import logging
import threading
from functools import lru_cache
from pathlib import Path
from typing import Optional

from PIL import Image, ImageOps

from backend import config
from backend.schemas import DiseasePrediction, LabelScore

log = logging.getLogger(__name__)

FUNGAL_WORDS = ("rust", "spot", "blast", "blight")
TARGET_CROPS = ("wheat", "rice")
OTHER_CROPS = ("corn", "potato")
INVALID_LABEL = "Invalid"

_lock = threading.Lock()


# ------------------------------------------------------------------ label maths


def parse_label(label: str) -> tuple[str, str]:
    """Split a model label like 'Wheat___Yellow_Rust' into ('wheat', 'yellow rust').

    Labels without a crop part (only 'Invalid' today) give ('none', 'invalid').
    """
    if "___" not in label:
        return "none", label.strip().lower()
    crop, condition = label.split("___", 1)
    return crop.strip().lower(), condition.replace("_", " ").strip().lower()


def category_for(label: str) -> str:
    """Map a model label to our category.

    Order matters: 'Invalid' -> not_a_leaf; any corn/potato label -> other_crop
    (even Corn Common Rust, because we only advise on wheat and rice);
    '... Healthy' -> healthy; rust/spot/blast/blight -> fungal_disease;
    anything else -> unknown.
    """
    crop, condition = parse_label(label)
    if label == INVALID_LABEL or condition == "invalid":
        return "not_a_leaf"
    if crop in OTHER_CROPS:
        return "other_crop"
    if crop not in TARGET_CROPS:
        return "unknown"
    if "healthy" in condition:
        return "healthy"
    if any(word in condition for word in FUNGAL_WORDS):
        return "fungal_disease"
    return "unknown"


def crop_labels(labels: list[str], crop: str) -> list[str]:
    """All model labels that belong to one crop (e.g. the 3 wheat labels)."""
    return [lab for lab in labels if parse_label(lab)[0] == crop]


def restrict_to_crop(scores: dict[str, float], crop: Optional[str]) -> tuple[str, float]:
    """Best label when only the farmer's crop classes are allowed.

    The crop's probabilities are divided by their sum, so they add up to 1
    again. Example: wheat scores 0.2, 0.1, 0.1 -> renormalised 0.5, 0.25, 0.25.
    If the crop is unknown (or has no classes) we fall back to the plain top
    label and score. If the crop's total is 0 we return equal shares.
    """
    allowed = crop_labels(list(scores), (crop or "").lower())
    if not allowed:
        best = max(scores, key=scores.get)
        return best, float(scores[best])
    total = sum(scores[lab] for lab in allowed)
    if total <= 0:
        return allowed[0], 1.0 / len(allowed)
    best = max(allowed, key=lambda lab: scores[lab])
    return best, float(scores[best] / total)


def build_prediction(
    scores: dict[str, float], crop_hint: Optional[str], tta: bool = False, crop_mode: str = "full"
) -> DiseasePrediction:
    """Turn a full softmax (label -> probability) into a DiseasePrediction."""
    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
    top_label, top_score = ranked[0]
    in_label, in_score = restrict_to_crop(scores, crop_hint)
    return DiseasePrediction(
        top_label=top_label,
        top_score=round(float(top_score), 6),
        top3=[LabelScore(label=lab, score=round(float(s), 6)) for lab, s in ranked[:3]],
        crop_of_top=parse_label(top_label)[0],
        category=category_for(top_label),
        in_crop_label=in_label,
        in_crop_score=round(float(in_score), 6),
        raw_scores={lab: round(float(s), 6) for lab, s in scores.items()},
        tta=tta,
        crop_mode=crop_mode,
    )


def fallback_prediction(error: str) -> DiseasePrediction:
    """Safe result when the model cannot run. The caller must flag a warning."""
    return DiseasePrediction(top_label="unknown", top_score=0.0, category="unknown", error=error)


# ------------------------------------------------------------------ model


@lru_cache(maxsize=1)
def load_model():
    """Load the image processor and model once. Uses the local copy if present."""
    import torch
    from transformers import AutoImageProcessor, AutoModelForImageClassification

    source = str(config.DISEASE_MODEL_DIR) if (config.DISEASE_MODEL_DIR / "config.json").exists() else config.DISEASE_MODEL_ID
    log.info("Loading disease model from %s", source)
    processor = AutoImageProcessor.from_pretrained(source)
    model = AutoModelForImageClassification.from_pretrained(source)
    model.eval()
    torch.set_num_threads(max(1, min(4, torch.get_num_threads())))
    return processor, model


def model_labels() -> list[str]:
    """The real label list, read from the model config (id2label)."""
    _, model = load_model()
    return [model.config.id2label[i] for i in range(len(model.config.id2label))]


def load_image(image_path: str | Path, crop_mode: str = "full") -> Image.Image:
    """Open a photo as RGB, fix phone rotation (EXIF), optionally centre-crop to a square.

    The image processor resizes to 224x224 without keeping the aspect ratio,
    so a tall phone photo is squashed in 'full' mode. 'center' keeps the middle
    square instead (the leaf is usually in the middle).
    """
    img = Image.open(image_path)
    img = ImageOps.exif_transpose(img).convert("RGB")
    if crop_mode == "center":
        w, h = img.size
        side = min(w, h)
        left, top = (w - side) // 2, (h - side) // 2
        img = img.crop((left, top, left + side, top + side))
    return img


def softmax_scores(images: list[Image.Image]) -> list[dict[str, float]]:
    """Run the model on a batch of images and return one softmax dict per image."""
    import torch

    processor, model = load_model()
    labels = model_labels()
    with _lock, torch.inference_mode():
        inputs = processor(images=images, return_tensors="pt")
        probs = torch.softmax(model(**inputs).logits, dim=-1)
    return [{labels[i]: float(p[i]) for i in range(len(labels))} for p in probs]


def scores_for_image(image_path: str | Path, tta: bool = False, crop_mode: str = "full") -> dict[str, float]:
    """Full softmax for one photo; with tta, average original + horizontal flip."""
    img = load_image(image_path, crop_mode)
    batch = [img, ImageOps.mirror(img)] if tta else [img]
    results = softmax_scores(batch)
    if len(results) == 1:
        return results[0]
    return {lab: sum(r[lab] for r in results) / len(results) for lab in results[0]}


def predict(
    image_path: str | Path,
    crop_hint: Optional[str],
    tta: Optional[bool] = None,
    crop_mode: Optional[str] = None,
) -> DiseasePrediction:
    """Classify a leaf photo. Never raises: on failure returns a flagged fallback.

    crop_hint is the farmer's crop ('wheat' or 'rice'); it only affects
    in_crop_label / in_crop_score. tta and crop_mode default to config.py.
    """
    tta = config.DISEASE_TTA if tta is None else tta
    crop_mode = crop_mode or config.DISEASE_CROP_MODE
    try:
        scores = scores_for_image(image_path, tta=tta, crop_mode=crop_mode)
        return build_prediction(scores, crop_hint, tta=tta, crop_mode=crop_mode)
    except Exception as exc:  # noqa: BLE001 - we must not crash the agent
        log.exception("Disease model failed on %s", image_path)
        return fallback_prediction(f"{type(exc).__name__}: {exc}")
