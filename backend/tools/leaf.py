"""Leaf check: measure the damage, ask Gemini for a second opinion, decide.

Three parts (CLAUDE.md sections 5.2 to 5.4 and the leaf rules in section 6):

1. measure(image_path, run_id): plain OpenCV colour maths. Share of the leaf
   that is yellow/brown, plus a marked copy with those pixels painted red.
2. gemini_check(image_path, crop_hint, candidate_labels): Gemini looks at the
   photo and picks ONE label from the same list the model uses (multiple choice).
3. decide_leaf(pred, check, crop_hint): plain Python rules join the model and
   Gemini. Gemini understands; this code decides.
"""

from __future__ import annotations

import io
import logging
from pathlib import Path
from typing import Literal, Optional

import numpy as np
from PIL import Image, ImageOps
from pydantic import create_model

from backend import config, gemini
from backend.schemas import DiseasePrediction, LeafCheck, LeafMeasure, LeafResult
from backend.tools import disease

log = logging.getLogger(__name__)

# ------------------------------------------------------------------ measure settings
MEASURE_WIDTH = 600  # resize to this width before measuring (keeps the maths fast and comparable)
# OpenCV HSV: H is 0-180, S and V are 0-255. Background = grey/white (low S) or dark (low V).
BG_MIN_S = 0.22 * 255
BG_MIN_V = 0.18 * 255
GREEN_HUE = (35, 85)  # healthy green tissue
LESION_HUE = (7, 34)  # yellow / brown tissue (rust pustules, spots, yellowing)
MARK_BGR = (0, 0, 255)  # red, painted over lesion pixels
# Leaf region (so brown soil, straw and dry leaves are not counted as lesion):
LEAF_CLOSE_PX = 15  # closing kernel: bridges small spots and pustules inside green leaf
LEAF_MAX_HOLE = 0.05  # fill holes inside the leaf region up to 5% of the image (big lesions)
LEAF_MIN_PART = 0.005  # drop green bits smaller than 0.5% of the image (weeds, specks)

NONE_LABEL = "none"
GEMINI_MAX_SIDE = 1024  # shrink photos before sending to Gemini (fewer tokens, faster)


# ------------------------------------------------------------------ 1. measure


def _load_rgb(image_path: str | Path) -> np.ndarray:
    """Open a photo as an RGB numpy array, with phone rotation (EXIF) fixed."""
    with Image.open(image_path) as img:
        return np.asarray(ImageOps.exif_transpose(img).convert("RGB"))


def lesion_masks(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return (green_mask, lesion_mask) as boolean arrays for an RGB image.

    Pixels with low saturation or low brightness are background and belong to
    neither mask. Hues outside both ranges (red, blue, purple) are ignored too.
    """
    import cv2

    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    foreground = (s >= BG_MIN_S) & (v >= BG_MIN_V)
    green = foreground & (h >= GREEN_HUE[0]) & (h <= GREEN_HUE[1])
    lesion = foreground & (h >= LESION_HUE[0]) & (h <= LESION_HUE[1])
    return green, lesion


def leaf_region(green: np.ndarray) -> np.ndarray:
    """The area covered by green leaf, including the spots inside it.

    1. Close the green mask (LEAF_CLOSE_PX) so small pustules/spots between green
       pixels become part of the leaf.
    2. Drop green pieces smaller than LEAF_MIN_PART of the image.
    3. Fill holes that are fully enclosed by leaf and smaller than LEAF_MAX_HOLE
       of the image (bigger lesions). Large enclosed areas stay out: in field
       photos those are usually soil seen between leaves.
    Brown soil, straw or dry leaves that are not inside green leaf stay outside.
    """
    import cv2

    area = green.size
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (LEAF_CLOSE_PX, LEAF_CLOSE_PX))
    region = cv2.morphologyEx(green.astype(np.uint8), cv2.MORPH_CLOSE, kernel)

    n, labels, stats, _ = cv2.connectedComponentsWithStats(region, connectivity=8)
    keep = np.zeros(n, bool)
    keep[1:] = stats[1:, cv2.CC_STAT_AREA] >= LEAF_MIN_PART * area
    region = keep[labels]

    # holes = background components that do not touch the image border
    n, labels, stats, _ = cv2.connectedComponentsWithStats((~region).astype(np.uint8), connectivity=4)
    h, w = region.shape
    border = set(np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]])).tolist())
    fill = np.zeros(n, bool)
    for i in range(1, n):
        if i not in border and stats[i, cv2.CC_STAT_AREA] <= LEAF_MAX_HOLE * area:
            fill[i] = True
    return region | fill[labels]


def measure(image_path: str | Path, run_id: str) -> LeafMeasure:
    """Measure yellow/brown damage on a leaf photo and save a marked copy.

    Steps: resize to 600 px wide, convert to HSV, drop background, count green
    and yellow/brown pixels, lesion_pct = lesion / (green + lesion) x 100.
    The marked image (yellow/brown painted red) is saved to
    files/<run_id>/leaf_marked.jpg. Never raises: returns error on failure.
    """
    import cv2

    try:
        rgb = _load_rgb(image_path)
        h, w = rgb.shape[:2]
        new_h = max(1, round(h * MEASURE_WIDTH / w))
        rgb = cv2.resize(rgb, (MEASURE_WIDTH, new_h), interpolation=cv2.INTER_AREA)
        green, lesion = lesion_masks(rgb)
        region = leaf_region(green)
        green, lesion = green & region, lesion & region
        leaf_px = int(green.sum() + lesion.sum())
        pct = round(100.0 * float(lesion.sum()) / leaf_px, 1) if leaf_px else 0.0

        marked = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        marked[lesion] = MARK_BGR
        out_dir = config.ROOT_DIR / "files" / run_id
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / "leaf_marked.jpg"
        ok, buf = cv2.imencode(".jpg", marked, [cv2.IMWRITE_JPEG_QUALITY, 88])
        if not ok:
            raise RuntimeError("could not encode marked image")
        out_path.write_bytes(buf.tobytes())  # works with any path (cv2.imwrite fails on some Windows paths)
        return LeafMeasure(lesion_pct=pct, marked_image_path=str(out_path), leaf_pixels=leaf_px)
    except Exception as exc:  # noqa: BLE001 - never crash the agent
        log.exception("leaf.measure failed on %s", image_path)
        return LeafMeasure(error=f"{type(exc).__name__}: {exc}")


# ------------------------------------------------------------------ 2. gemini_check

SYSTEM_PROMPT = (
    "You are a cautious plant doctor for small wheat and rice farmers in Punjab, Pakistan. "
    "You look at one phone photo of a leaf. Describe only what is clearly visible in the photo; "
    "do not guess beyond it. If you are unsure, choose 'none' and give a low confidence. "
    "Never give a dose, quantity or brand of any chemical."
)


def _label_text(label: str) -> str:
    """'Wheat___Yellow_Rust' -> 'wheat yellow rust' (for the prompt)."""
    if label == NONE_LABEL:
        return "none of these / cannot tell"
    crop, condition = disease.parse_label(label)
    return f"{crop} {condition}"


def build_prompt(crop_hint: Optional[str], candidate_labels: list[str]) -> str:
    """The user prompt: the farmer's crop, the multiple-choice list, and the fields to fill."""
    options = "\n".join(f"- {lab}: {_label_text(lab)}" for lab in candidate_labels)
    return (
        f"The farmer says this crop is: {crop_hint or 'unknown'}.\n"
        "Choose exactly ONE label for this photo from this list (copy the label exactly):\n"
        f"{options}\n\n"
        "Also fill in:\n"
        "- is_leaf: true only if the photo mainly shows a plant leaf.\n"
        "- photo_ok: true if the leaf is in focus, well lit and close enough to judge.\n"
        "- crop_seen: wheat, rice, other (another plant) or unknown.\n"
        "- looks_sick: true if you see spots, rust, stripes, lesions or yellowing.\n"
        "- confidence: 0 to 1, how sure you are of chosen_label.\n"
        "- retake_hint_en: if photo_ok is false or is_leaf is false, one short tip for a better photo; else empty."
    )


def _check_schema(candidate_labels: list[str]):
    """A LeafCheck-like Pydantic model whose chosen_label is an enum of the candidates.

    Gemini's response_schema turns the Literal into an enum, so it can only
    answer with one of our labels.
    """
    return create_model(
        "LeafCheckAnswer",
        is_leaf=(bool, ...),
        photo_ok=(bool, ...),
        crop_seen=(Literal["wheat", "rice", "other", "unknown"], ...),
        looks_sick=(bool, ...),
        chosen_label=(Literal[tuple(candidate_labels)], ...),  # type: ignore[valid-type]
        confidence=(float, ...),
        retake_hint_en=(str, ...),
    )


def candidate_labels_for(crop: Optional[str], labels: Optional[list[str]] = None) -> list[str]:
    """The farmer's crop classes from the model config, plus 'none'."""
    labels = labels if labels is not None else disease.model_labels()
    return disease.crop_labels(labels, (crop or "").lower()) + [NONE_LABEL]


def _jpeg_bytes(image_path: str | Path) -> bytes:
    """Photo as JPEG bytes, longest side at most GEMINI_MAX_SIDE."""
    with Image.open(image_path) as img:
        img = ImageOps.exif_transpose(img).convert("RGB")
        img.thumbnail((GEMINI_MAX_SIDE, GEMINI_MAX_SIDE))
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=88)
        return buf.getvalue()


def gemini_check(image_path: str | Path, crop_hint: Optional[str], candidate_labels: list[str]) -> LeafCheck:
    """Gemini's second opinion on the leaf photo (multiple choice over candidate_labels).

    candidate_labels should be the farmer's crop classes + 'none'
    (see candidate_labels_for). Never raises: on failure returns a LeafCheck
    with error set; decide_leaf then answers not_sure.
    """
    labels = list(dict.fromkeys(candidate_labels + ([] if NONE_LABEL in candidate_labels else [NONE_LABEL])))
    try:
        parts = [gemini.image_part(_jpeg_bytes(image_path)), build_prompt(crop_hint, labels)]
    except Exception as exc:  # noqa: BLE001
        return LeafCheck(error=f"could not read photo: {type(exc).__name__}: {exc}")
    answer = gemini.ask_json(parts, _check_schema(labels), system=SYSTEM_PROMPT)
    if answer is None:
        return LeafCheck(error=f"Gemini unavailable: {gemini.last_error or 'no answer'}")
    data = answer.model_dump()
    data["confidence"] = min(1.0, max(0.0, float(data["confidence"])))
    if data["chosen_label"] not in labels:  # belt and braces; the enum should prevent this
        data["chosen_label"] = NONE_LABEL
    return LeafCheck(**data)


# ------------------------------------------------------------------ 3. decide_leaf


def decide_leaf(
    pred: DiseasePrediction,
    check: Optional[LeafCheck],
    crop_hint: Optional[str],
    lesion_pct: Optional[float] = None,
    threshold: Optional[float] = None,
) -> LeafResult:
    """Join the model and Gemini into one verdict (CLAUDE.md section 6), in this order:

    1. retake   : Gemini says not a leaf or photo not ok, or the model's top label is Invalid.
    2. not_sure : model's top crop is not the farmer's crop, or Gemini's chosen label is
                  not the model's in-crop label, or the in-crop score is below the threshold.
                  Also not_sure when the model or Gemini failed (no second opinion = no certainty).
    3. healthy  : both say healthy (they agree by now, so the shared label is a Healthy one).
    4. confident: otherwise (both agree on the same disease, score above threshold).
    """
    threshold = config.DISEASE_CONFIDENCE_THRESHOLD if threshold is None else threshold
    crop = (crop_hint or "").lower()
    score = float(pred.in_crop_score)
    guess = pred.in_crop_label

    def result(verdict, reason, label=guess, category="unknown"):
        return LeafResult(
            verdict=verdict, label=label, category=category,
            model_score=round(score, 3), lesion_pct=lesion_pct, reason_en=reason,
        )

    gemini_ok = check is not None and check.error is None

    # 1. retake
    if gemini_ok and not check.is_leaf:
        return result("retake", "Gemini does not see a leaf in this photo. " + (check.retake_hint_en or ""), NONE_LABEL, "not_a_leaf")
    if gemini_ok and not check.photo_ok:
        return result("retake", "The photo is not clear enough to judge. " + (check.retake_hint_en or ""), NONE_LABEL)
    if pred.top_label == disease.INVALID_LABEL:
        return result("retake", "The disease model says this is not a crop leaf (Invalid).", NONE_LABEL, "not_a_leaf")

    # 2. not_sure
    if pred.error:
        return result("not_sure", f"The disease model could not run ({pred.error}).")
    if pred.crop_of_top != crop:
        return result("not_sure", f"The model's best match is a {pred.crop_of_top} label ({pred.top_label}), not {crop or 'the farmer crop'}.")
    if not gemini_ok:
        why = check.error if check is not None else "no Gemini check"
        return result("not_sure", f"No second opinion from Gemini ({why}), so we cannot be sure.")
    if check.chosen_label != guess:
        return result("not_sure", f"Model says {guess}, Gemini says {check.chosen_label}: they disagree.")
    if score < threshold:
        return result("not_sure", f"Model and Gemini agree on {guess}, but the model score {score:.2f} is below {threshold:.2f}.")

    # 3. healthy / 4. confident
    category = disease.category_for(guess)
    if category == "healthy":
        return result("healthy", f"Model ({score:.2f}) and Gemini both say healthy.", guess, "healthy")
    return result("confident", f"Model ({score:.2f}) and Gemini agree: {guess}.", guess, category)
