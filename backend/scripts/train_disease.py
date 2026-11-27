"""Fine-tune the leaf disease model (ViT-tiny) on licensed wheat/rice photos, on CPU.

Starts from wambugu71/crop_leaf_diseases_vit and keeps its 13-class head, so
nothing else in the app changes. Training photos come from
backend/scripts/fetch_train_images.py (data/train/manifest.csv); none of them
is in the eval set, and some whole sources are held out for an honest test.

- 85/15 split of the training photos for picking the best epoch (validation)
- class-balanced sampling, light augmentation (crop, flips, rotation, colour)
- AdamW, cosine learning rate, label smoothing
- saves the best epoch to models/crop_leaf_diseases_vit_ft/

Run:  python -m backend.scripts.train_disease [--epochs 6]
Afterwards compare with:  python -m backend.scripts.eval_disease --model-dir models/crop_leaf_diseases_vit_ft
"""

from __future__ import annotations

import argparse
import csv
import math
import os
import random
import time
from collections import Counter
from pathlib import Path

import torch
from PIL import Image, ImageEnhance, ImageOps
from transformers import AutoImageProcessor, AutoModelForImageClassification

from backend import config

TRAIN_DIR = config.ROOT_DIR / ".cache" / "train"
MANIFEST = config.ROOT_DIR / "data" / "train" / "manifest.csv"
OUT_DIR = config.ROOT_DIR / "models" / "crop_leaf_diseases_vit_ft"
SEED = 2026


def augment(img: Image.Image, rng: random.Random) -> Image.Image:
    """Random crop (60-100% of the area), flips, small rotation, colour jitter."""
    w, h = img.size
    scale = rng.uniform(0.6, 1.0)
    cw, ch = int(w * math.sqrt(scale)), int(h * math.sqrt(scale))
    x, y = rng.randint(0, w - cw), rng.randint(0, h - ch)
    img = img.crop((x, y, x + cw, y + ch))
    if rng.random() < 0.5:
        img = ImageOps.mirror(img)
    if rng.random() < 0.5:
        img = ImageOps.flip(img)
    img = img.rotate(rng.uniform(-20, 20), resample=Image.BILINEAR, expand=False)
    for enhancer in (ImageEnhance.Brightness, ImageEnhance.Contrast, ImageEnhance.Color):
        img = enhancer(img).enhance(rng.uniform(0.75, 1.25))
    return img


def load_rows() -> list[tuple[Path, str]]:
    """Photos from the manifest; if it is not written yet, from the .cache/train/<label>/ folders."""
    if not MANIFEST.exists():
        return [(p, p.parent.name) for p in sorted(TRAIN_DIR.glob("*/*.jpg"))]
    with MANIFEST.open(newline="", encoding="utf-8") as fh:
        return [(TRAIN_DIR / r["path"], r["label"]) for r in csv.DictReader(fh) if (TRAIN_DIR / r["path"]).exists()]


def split(rows, val_share=0.15):
    """Stratified train/validation split with a fixed seed."""
    rng = random.Random(SEED)
    train, val = [], []
    for label in sorted({lab for _, lab in rows}):
        items = [r for r in rows if r[1] == label]
        rng.shuffle(items)
        k = max(1, round(len(items) * val_share))
        val += items[:k]
        train += items[k:]
    return train, val


def batches(items, size):
    for i in range(0, len(items), size):
        yield items[i : i + size]


def evaluate(model, processor, items, label2id) -> float:
    model.eval()
    correct = 0
    with torch.inference_mode():
        for chunk in batches(items, 32):
            imgs = [Image.open(p).convert("RGB") for p, _ in chunk]
            logits = model(**processor(images=imgs, return_tensors="pt")).logits
            pred = logits.argmax(-1).tolist()
            correct += sum(p == label2id[lab] for p, (_, lab) in zip(pred, chunk))
    return correct / len(items)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=6)
    parser.add_argument("--lr", type=float, default=3e-5)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--out", type=Path, default=OUT_DIR, help="where to save the best epoch")
    args = parser.parse_args()
    out_dir = args.out

    torch.manual_seed(SEED)
    torch.set_num_threads(os.cpu_count() or 4)
    rng = random.Random(SEED)

    base = config.ROOT_DIR / "models" / "crop_leaf_diseases_vit"  # always start from the original
    processor = AutoImageProcessor.from_pretrained(base)
    model = AutoModelForImageClassification.from_pretrained(base)
    label2id = {lab: int(i) for lab, i in model.config.label2id.items()}

    rows = load_rows()
    train, val = split(rows)
    counts = Counter(lab for _, lab in train)
    print(f"train {len(train)} / val {len(val)} photos; per class {dict(counts)}")

    # Class-balanced: each epoch draws len(train) photos, every class equally likely.
    weights = [1.0 / counts[lab] for _, lab in train]
    steps_per_epoch = math.ceil(len(train) / args.batch)
    total_steps = steps_per_epoch * args.epochs
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.05)
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: min(1.0, (s + 1) / steps_per_epoch) * 0.5 * (1 + math.cos(math.pi * s / total_steps))
    )
    loss_fn = torch.nn.CrossEntropyLoss(label_smoothing=0.1)

    best = evaluate(model, processor, val, label2id)
    print(f"epoch 0 (original model): val accuracy {best:.3f}")
    best_epoch = 0
    for epoch in range(1, args.epochs + 1):
        model.train()
        start, total_loss = time.time(), 0.0
        drawn = rng.choices(train, weights=weights, k=len(train))
        for chunk in batches(drawn, args.batch):
            imgs = [augment(Image.open(p).convert("RGB"), rng) for p, _ in chunk]
            inputs = processor(images=imgs, return_tensors="pt")
            target = torch.tensor([label2id[lab] for _, lab in chunk])
            loss = loss_fn(model(**inputs).logits, target)
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
            total_loss += loss.item() * len(chunk)
        acc = evaluate(model, processor, val, label2id)
        print(f"epoch {epoch}: loss {total_loss / len(drawn):.3f}, val accuracy {acc:.3f}, {time.time() - start:.0f} s")
        if acc > best:
            best, best_epoch = acc, epoch
            model.save_pretrained(out_dir)
            processor.save_pretrained(out_dir)
    print(f"best epoch {best_epoch} (val accuracy {best:.3f})" + ("" if best_epoch else "; original model was best, nothing saved"))


if __name__ == "__main__":
    main()
