"""Add rice training photos from the Hugging Face dataset ashu010/agridrone-data.

Licence on the dataset card: MIT (a compilation; the uploader re-shares other
public sets). Only the folder Rice_Leaf_AUG/{Brown Spot, Leaf Blast, Healthy Rice Leaf}
is used: its wheat folders were checked and are mislabelled (e.g. rice photos
inside wheat_healthy), and its labels were partly made by a classifier.

- skips augmented copies such as "IMG (1).jpg"
- drops any photo that looks like an eval photo (perceptual hash), so the
  test set stays clean
- appends rows to data/train/manifest.csv, photos go to .cache/train/<label>/

Run:  python -m backend.scripts.fetch_hf_rice [--per-class 120]
"""

from __future__ import annotations

import argparse
import csv
import io
import random
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from huggingface_hub import HfApi, hf_hub_url
from PIL import Image, ImageOps

from backend import config
from backend.scripts.remote_zip import UA

REPO = "ashu010/agridrone-data"
REVISION = "b16bdf8fa2c7cf617f2c3dab981fe2f8d6a1ddfa"  # the commit the user linked
PAGE = f"https://huggingface.co/datasets/{REPO}"
LICENCE = "MIT (dataset card)"
FOLDERS = {
    "Rice_Leaf_AUG/Brown Spot": "Rice___Brown_Spot",
    "Rice_Leaf_AUG/Leaf Blast": "Rice___Leaf_Blast",
    "Rice_Leaf_AUG/Healthy Rice Leaf": "Rice___Healthy",
}
TRAIN_DIR = config.ROOT_DIR / ".cache" / "train"
MANIFEST = config.ROOT_DIR / "data" / "train" / "manifest.csv"
EVAL_DIR = config.ROOT_DIR / "data" / "eval"
AUG_COPY = re.compile(r"\(\d+\)$")


def ahash(img: Image.Image, size: int = 16) -> int:
    """Average hash: 256 bits that stay almost the same for resized/re-saved copies."""
    small = img.convert("L").resize((size, size), Image.BILINEAR)
    px = list(small.getdata())
    mean = sum(px) / len(px)
    return sum(1 << i for i, p in enumerate(px) if p > mean)


def near(h: int, hashes: list[int], max_bits: int = 20) -> bool:
    return any(bin(h ^ o).count("1") <= max_bits for o in hashes)


def eval_hashes() -> list[int]:
    out = []
    with (EVAL_DIR / "manifest.csv").open(newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            p = EVAL_DIR / r["path"]
            if p.exists():
                out.append(ahash(ImageOps.exif_transpose(Image.open(p)).convert("RGB")))
    return out


def download(url: str) -> bytes:
    import urllib.request

    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read()
        except Exception:  # noqa: BLE001
            if attempt == 2:
                raise
    return b""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--per-class", type=int, default=120)
    args = parser.parse_args()

    api = HfApi()
    test_hashes = eval_hashes()
    print(f"{len(test_hashes)} eval photos hashed")
    rows, dropped = [], 0
    for folder, label in FOLDERS.items():
        files = [
            f.path
            for f in api.list_repo_tree(REPO, path_in_repo=folder, repo_type="dataset", revision=REVISION)
            if f.path.lower().endswith((".jpg", ".jpeg", ".png")) and not AUG_COPY.search(Path(f.path).stem)
        ]
        chosen = random.Random(f"hf-{folder}").sample(sorted(files), min(args.per_class, len(files)))
        print(f"{folder}: {len(files)} originals, taking {len(chosen)}")

        def work(path: str):
            out = TRAIN_DIR / label / f"hfagri_{Path(path).stem.replace(' ', '_')}.jpg"
            if out.exists():
                return out, True
            img = ImageOps.exif_transpose(Image.open(io.BytesIO(download(hf_hub_url(REPO, path, repo_type="dataset", revision=REVISION))))).convert("RGB")
            if near(ahash(img), test_hashes):
                return None, False
            img.thumbnail((448, 448))
            out.parent.mkdir(parents=True, exist_ok=True)
            img.save(out, "JPEG", quality=92)
            return out, True

        with ThreadPoolExecutor(6) as ex:
            for out, ok in ex.map(work, chosen):
                if not ok:
                    dropped += 1
                    continue
                rows.append([out.relative_to(TRAIN_DIR).as_posix(), label, PAGE, LICENCE])
    existing = set()
    if MANIFEST.exists():
        with MANIFEST.open(newline="", encoding="utf-8") as fh:
            existing = {r["path"] for r in csv.DictReader(fh)}
    new = [r for r in rows if r[0] not in existing]
    with MANIFEST.open("a", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerows(new)
    print(f"added {len(new)} photos; dropped {dropped} that looked like eval photos")


if __name__ == "__main__":
    main()
