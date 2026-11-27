"""Collect licensed TRAINING photos for fine-tuning the disease model.

Same CC BY 4.0 datasets as fetch_eval_images.py, but:
- every photo already in data/eval/manifest.csv is excluded (no train/test overlap),
- some sources are NOT used for training at all (HELDOUT_SOURCES), so the eval
  can also report accuracy on photo sources the fine-tuned model never saw,
- photos are shrunk to at most 448 px on the long side to save disk; the model
  works at 224 px anyway.

Output: .cache/train/<label>/<source>_<name>.jpg (git-ignored) and
data/train/manifest.csv (path,label,source_url,licence, committed as a record).

Run:  python -m backend.scripts.fetch_train_images
"""

from __future__ import annotations

import csv
import io
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageOps

from backend import config
from backend.scripts.fetch_eval_images import (
    BD5_PAGE,
    CACHE,
    IMAGE_EXT,
    LIC,
    LOOKUP,
    ZIPS,
    is_original,
    mendeley_url,
    pick,
)
from backend.scripts.remote_zip import open_remote_zip

TRAIN_DIR = config.ROOT_DIR / ".cache" / "train"
MANIFEST = config.ROOT_DIR / "data" / "train" / "manifest.csv"
EVAL_MANIFEST = config.ROOT_DIR / "data" / "eval" / "manifest.csv"
MAX_SIDE = 448
WORKERS = 4

# Sources never used for training: the eval reports them as "unseen".
HELDOUT_SOURCES = ("iari", "rl06b", "rl06h")

# (source, member prefix or file-name prefix, label, count)
PLAN = [
    ("jic", "YellowRust", "Wheat___Yellow_Rust", 45),
    ("jic", "BrownRust", "Wheat___Brown_Rust", 45),
    ("jic", "Healthy", "Wheat___Healthy", 45),
    ("riceleafbd", "Original Images/Brown Spot/", "Rice___Brown_Spot", 90),
    ("riceleafbd", "Original Images/Healthy Leaf/", "Rice___Healthy", 30),
    ("bd5", "RiceLeafBD/Normal_Leaf/", "Rice___Healthy", 60),
    ("bd5", "RiceLeafBD/Blast/", "Rice___Leaf_Blast", 90),
    ("cosev", "CoSev/curl_stage1/", "Invalid", 15),
    ("cosev", "CoSev/curl_stage2/", "Invalid", 15),
    ("soilclass", "sample/train_data/", "Invalid", 6),
]


def eval_members() -> set[str]:
    """File names already used by the eval set (exact names written by fetch_eval_images)."""
    with EVAL_MANIFEST.open(newline="", encoding="utf-8-sig") as fh:
        return {Path(r["path"]).name for r in csv.DictReader(fh)}


def save_small(data: bytes, out: Path) -> None:
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    img.thumbnail((MAX_SIDE, MAX_SIDE))
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "JPEG", quality=92)


def out_path(source: str, member: str, label: str) -> Path:
    return TRAIN_DIR / label / f"{source}_{Path(member).stem.replace(' ', '_')}.jpg"


def zip_url(source: str) -> str:
    url, _ = ZIPS[source]
    return url or mendeley_url(*LOOKUP[source])


def fetch_zip(source: str, steps: list[tuple], used: set[str]) -> list[list[str]]:
    url = zip_url(source)
    zf, _ = open_remote_zip(url)
    names = [i.filename for i in zf.infolist() if not i.is_dir() and i.filename.lower().endswith(IMAGE_EXT)]
    jobs, rows = [], []
    for _, prefix, label, count in steps:
        match = (lambda n: n.startswith(prefix)) if "/" in prefix else (lambda n: Path(n).name.startswith(prefix))
        pool = [n for n in names if match(n) and is_original(n) and f"{source}_{Path(n).name.replace(' ', '_')}" not in used]
        chosen = pick(pool, count, f"train-{source}-{prefix}")
        jobs += [(m, label) for m in chosen]
        print(f"  {source} {prefix}: {len(chosen)} of {len(pool)} unused")

    def work(chunk):
        z, _ = open_remote_zip(url)  # one connection per worker; zipfile is not thread-safe
        for member, label in chunk:
            out = out_path(source, member, label)
            if not out.exists():
                save_small(z.read(member), out)

    chunks = [jobs[i::WORKERS] for i in range(WORKERS)]
    with ThreadPoolExecutor(WORKERS) as ex:
        list(ex.map(work, chunks))
    page = ZIPS[source][1]
    rows += [[out_path(source, m, lab).relative_to(TRAIN_DIR).as_posix(), lab, page, LIC] for m, lab in jobs]
    return rows


def fetch_bd5_train(steps: list[tuple], used: set[str]) -> list[list[str]]:
    rar = CACHE / "bd5.rar"
    if not rar.exists():
        raise SystemExit("Run fetch_eval_images first (it downloads bd5.rar)")
    listing = subprocess.run(["tar", "-tf", str(rar)], capture_output=True, text=True, check=True).stdout.splitlines()
    names = [n for n in listing if n.lower().endswith(IMAGE_EXT)]
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for _, prefix, label, count in steps:
            pool = [n for n in names if n.startswith(prefix) and is_original(n) and f"bd5_{Path(n).name}" not in used]
            chosen = pick(pool, count, f"train-bd5-{prefix}")
            subprocess.run(["tar", "-xf", str(rar), "-C", tmp, *chosen], check=True)
            for m in chosen:
                out = out_path("bd5", m, label)
                save_small((Path(tmp) / m).read_bytes(), out)
                rows.append([out.relative_to(TRAIN_DIR).as_posix(), label, BD5_PAGE, LIC])
            print(f"  bd5 {prefix}: {len(chosen)} of {len(pool)} unused")
    return rows


def main() -> None:
    used = eval_members()
    assert not any(s[0] in HELDOUT_SOURCES for s in PLAN), "held-out source in training plan"
    rows = []
    for source in dict.fromkeys(s[0] for s in PLAN):
        steps = [s for s in PLAN if s[0] == source]
        print(f"Source {source}")
        rows += fetch_bd5_train(steps, used) if source == "bd5" else fetch_zip(source, steps, used)
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    with MANIFEST.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["path", "label", "source_url", "licence"])
        w.writerows(rows)
    print(f"{len(rows)} training photos -> {TRAIN_DIR}; manifest {MANIFEST}")


if __name__ == "__main__":
    main()
