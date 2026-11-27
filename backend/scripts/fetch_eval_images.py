"""Collect the disease-model evaluation set from openly licensed datasets.

Every source below is CC BY 4.0 (checked on its dataset page, Nov 2026).
Photos are sampled at random with a fixed seed, so the run can be repeated.
Big .zip archives are not downloaded: single photos are read out of them with
HTTP Range requests (remote_zip.py). The small BD5 .rar is downloaded once to
.cache/datasets and read with the Windows/libarchive `tar`.

Output: data/eval/images/internet/<class>/<source>_<name> and one row per photo in
data/eval/manifest.csv (rows for 'own' photos already in the manifest are kept).

Run:  python -m backend.scripts.fetch_eval_images
"""

from __future__ import annotations

import csv
import random
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path

from backend import config
from backend.scripts.remote_zip import UA, open_remote_zip

EVAL_DIR = config.ROOT_DIR / "data" / "eval"
CACHE = config.ROOT_DIR / ".cache" / "datasets"
SEED = 2026
IMAGE_EXT = (".jpg", ".jpeg", ".png")
LIC = "CC BY 4.0"

MENDELEY = "https://data.mendeley.com/public-files/datasets"
JIC_ZIP = "https://zenodo.org/records/7573133/files/Long%202023%20Plant%20Path%20999%20photos.zip?download=1"
ZIPS = {
    "jic": (JIC_ZIP, "https://zenodo.org/records/7573133"),
    "riceleafbd": (f"{MENDELEY}/kx9rx8p2mz/files/fdab2bd9-ed8b-4156-8d96-0b5d8f18f4ed/file_downloaded", "https://data.mendeley.com/datasets/kx9rx8p2mz"),
    "iari": (None, "https://data.mendeley.com/datasets/th422bg4yd"),  # url looked up (WheatLeafRust.zip)
    "rl06h": (None, "https://data.mendeley.com/datasets/4sdw6gstgs"),  # healthy.zip
    "rl06b": (None, "https://data.mendeley.com/datasets/4sdw6gstgs"),  # brown spot.zip
    "soilmoist": (None, "https://data.mendeley.com/datasets/skcc44yvvg"),
    "soilclass": (None, "https://data.mendeley.com/datasets/6mx34nshm4"),
    "cosev": (None, "https://data.mendeley.com/datasets/y7544ghy3y"),  # CoSev.zip (cotton)
}
LOOKUP = {  # source -> (dataset id, file name in the dataset)
    "iari": ("th422bg4yd", "WheatLeafRust.zip"),
    "rl06h": ("4sdw6gstgs", "healthy.zip"),
    "rl06b": ("4sdw6gstgs", "brown spot.zip"),
    "soilmoist": ("skcc44yvvg", None),
    "soilclass": ("6mx34nshm4", None),
    "cosev": ("y7544ghy3y", "CoSev.zip"),
}
BD5_URL = f"{MENDELEY}/sjkptpgv79/files/4f00535b-3d8e-47a0-b9ec-ad5ed263e6ab/file_downloaded"
BD5_PAGE = "https://data.mendeley.com/datasets/sjkptpgv79"

# (source, member path prefix or file-name prefix, class folder, true_label, crop, count)
PLAN = [
    ("jic", "YellowRust", "wheat_yellow_rust", "Wheat___Yellow_Rust", "wheat", 25),
    ("jic", "BrownRust", "wheat_brown_rust", "Wheat___Brown_Rust", "wheat", 15),
    ("iari", "WheatLeafRust/test/diseased/", "wheat_brown_rust", "Wheat___Brown_Rust", "wheat", 10),
    ("jic", "Healthy", "wheat_healthy", "Wheat___Healthy", "wheat", 15),
    ("iari", "WheatLeafRust/test/control/", "wheat_healthy", "Wheat___Healthy", "wheat", 10),
    ("riceleafbd", "Original Images/Brown Spot/", "rice_brown_spot", "Rice___Brown_Spot", "rice", 15),
    ("rl06b", "brown spot/", "rice_brown_spot", "Rice___Brown_Spot", "rice", 10),
    ("riceleafbd", "Original Images/Healthy Leaf/", "rice_healthy", "Rice___Healthy", "rice", 10),
    ("rl06h", "healthy/", "rice_healthy", "Rice___Healthy", "rice", 5),
    ("bd5", "RiceLeafBD/Normal_Leaf/", "rice_healthy", "Rice___Healthy", "rice", 10),
    ("bd5", "RiceLeafBD/Blast/", "rice_leaf_blast", "Rice___Leaf_Blast", "rice", 25),
    ("soilmoist", "Soil_Moisture_Dataset/Before Augmentation/", "negative", "Invalid", "wheat", 4),
    ("soilclass", "sample/test_data/", "negative", "Invalid", "rice", 2),
    ("cosev", "CoSev/healthy/", "negative", "other_crop", "wheat", 4),
    ("cosev", "CoSev/leaf_enation/", "negative", "other_crop", "rice", 2),
]


def mendeley_url(dataset_id: str, filename: str | None) -> str:
    import json

    req = urllib.request.Request(f"https://data.mendeley.com/public-api/datasets/{dataset_id}", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        files = json.load(resp)["files"]
    f = next(f for f in files if filename is None or f["filename"] == filename)
    return f["content_details"]["download_url"]


def pick(names: list[str], count: int, key: str) -> list[str]:
    """Random but repeatable sample of member names."""
    rng = random.Random(f"{SEED}-{key}")
    names = sorted(names)
    return rng.sample(names, min(count, len(names)))


def is_original(name: str) -> bool:
    """Skip augmented copies such as IMG..._01.jpg or *_aug3.jpg."""
    stem = Path(name).stem.lower()
    return "aug" not in stem and not (len(stem) > 3 and stem[-3] == "_" and stem[-2:].isdigit())


def fetch_zip_members(source: str, steps: list[tuple]) -> list[list[str]]:
    url, page = ZIPS[source]
    if url is None:
        url = mendeley_url(*LOOKUP[source])
    zf, raw = open_remote_zip(url)
    names = [i.filename for i in zf.infolist() if not i.is_dir() and i.filename.lower().endswith(IMAGE_EXT)]
    rows = []
    for _, prefix, folder, label, crop, count in steps:
        if "/" in prefix:
            pool = [n for n in names if n.startswith(prefix) and is_original(n)]
        else:
            pool = [n for n in names if Path(n).name.startswith(prefix) and is_original(n)]
        for member in pick(pool, count, f"{source}-{prefix}"):
            out = EVAL_DIR / "images" / "internet" / folder / f"{source}_{Path(member).name.replace(' ', '_')}"
            if not out.exists():
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(zf.read(member))
            rows.append([out.relative_to(EVAL_DIR).as_posix(), crop, label, page, LIC])
        print(f"  {source} {prefix}: {count} picked from {len(pool)} (downloaded so far {raw.bytes_fetched / 1e6:.1f} MB)")
    return rows


def fetch_bd5(steps: list[tuple]) -> list[list[str]]:
    rar = CACHE / "bd5.rar"
    if not rar.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(BD5_URL, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=900) as resp, rar.open("wb") as fh:
            shutil.copyfileobj(resp, fh)
    listing = subprocess.run(["tar", "-tf", str(rar)], capture_output=True, text=True, check=True).stdout.splitlines()
    names = [n for n in listing if n.lower().endswith(IMAGE_EXT)]
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for _, prefix, folder, label, crop, count in steps:
            chosen = pick([n for n in names if n.startswith(prefix) and is_original(n)], count, f"bd5-{prefix}")
            subprocess.run(["tar", "-xf", str(rar), "-C", tmp, *chosen], check=True)
            for member in chosen:
                out = EVAL_DIR / "images" / "internet" / folder / f"bd5_{Path(member).name}"
                out.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(Path(tmp) / member, out)
                rows.append([out.relative_to(EVAL_DIR).as_posix(), crop, label, BD5_PAGE, LIC])
            print(f"  bd5 {prefix}: {len(chosen)} picked")
    return rows


def main() -> None:
    manifest = EVAL_DIR / "manifest.csv"
    kept = []
    if manifest.exists():
        with manifest.open(newline="", encoding="utf-8-sig") as fh:
            kept = [r for r in csv.reader(fh)][1:]
        kept = [r for r in kept if r and not r[0].startswith("images/internet/")]
    rows = []
    for source in dict.fromkeys(s[0] for s in PLAN):
        steps = [s for s in PLAN if s[0] == source]
        print(f"Source {source}")
        rows += fetch_bd5(steps) if source == "bd5" else fetch_zip_members(source, steps)
    with manifest.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["path", "crop", "true_label", "source_url", "licence"])
        w.writerows(rows + kept)
    print(f"Manifest: {len(rows)} internet rows + {len(kept)} other rows -> {manifest}")


if __name__ == "__main__":
    main()
