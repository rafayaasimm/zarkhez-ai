# Disease model evaluation set

Images are NOT committed (see .gitignore). Only `manifest.csv` and `report.md` are.

## What to collect (106 images minimum)

| Folder under `images/internet/` | `true_label` | `crop` | Count |
|---|---|---|---|
| `wheat_healthy/` | `Wheat___Healthy` | wheat | 15 |
| `wheat_yellow_rust/` | `Wheat___Yellow_Rust` | wheat | 15 |
| `wheat_brown_rust/` | `Wheat___Brown_Rust` | wheat | 15 |
| `rice_healthy/` | `Rice___Healthy` | rice | 15 |
| `rice_brown_spot/` | `Rice___Brown_Spot` | rice | 15 |
| `rice_leaf_blast/` | `Rice___Leaf_Blast` | rice | 15 |
| `negative/` | `Invalid` (not a leaf: soil, hand, sky, bottle, sacks) | the crop the farmer would pick | 5 |
| `negative/` | `other_crop` (leaf of cotton, sugarcane, maize, mango...) | the crop the farmer would pick | 5 |

Mix inside each class: whole-field shots, close-ups of one leaf, sun and shade,
leaf on a hand. Do not pick only perfect textbook photos.

**Own hold-out** (`images/own/<same class folders>/`, `source_url` = `own`,
`licence` = `own`): our own phone photos from Chiniot/Faisalabad fields.
Even 3 to 5 per class helps; these numbers are reported separately and are the
ones we trust most.

## Manifest row example

```
path,crop,true_label,source_url,licence
images/internet/wheat_yellow_rust/jic_0012.jpg,wheat,Wheat___Yellow_Rust,https://zenodo.org/records/7573133,CC BY 4.0
images/own/rice_leaf_blast/IMG_2041.jpg,rice,Rice___Leaf_Blast,own,own
images/internet/negative/cotton_01.jpg,wheat,other_crop,https://data.mendeley.com/datasets/xxxx,CC BY 4.0
```

## Licensed sources (all checked: CC BY 4.0 on the dataset page)

Wheat
- John Innes Centre, "Wheat disease images (small dataset)", 999 field photos incl. yellow rust, brown rust, healthy (1 GB zip): https://zenodo.org/records/7573133
- Wheat Leaf Dataset (Ethiopia): stripe (yellow) rust, healthy: https://data.mendeley.com/datasets/wgd66f8n6h
- Wheat nitrogen deficiency and leaf rust (IARI, India): leaf (brown) rust, control: https://data.mendeley.com/datasets/th422bg4yd

Rice
- Rice Leaf Disease Dataset: blast + brown spot, phone photos in the field: https://data.mendeley.com/datasets/z4hx2v3ywc
- RiceLeafBD (Sylhet/Dhaka): healthy, brown spot: https://data.mendeley.com/datasets/kx9rx8p2mz
- RiceLeafDisease-BD5: blast, normal leaf (its "Narrow Brown Spot" is a DIFFERENT disease; do not use it as brown spot): https://data.mendeley.com/datasets/sjkptpgv79
- Rice Leaf Disease Image Samples (Sethy et al.): blast, brown spot. Widely used on Kaggle, so likely in the model's training data; use only if short: https://data.mendeley.com/datasets/fwcj7stb8r

CC BY 4.0 means: credit the dataset (the manifest's `source_url` does that) and say if images were changed.
