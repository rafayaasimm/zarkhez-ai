# crop_leaf_diseases_vit_ft (Zarkhez AI fine-tune)

Fine-tuned from [wambugu71/crop_leaf_diseases_vit](https://huggingface.co/wambugu71/crop_leaf_diseases_vit)
(ViT-tiny, by Wambugu Kinyua; the model card states Apache 2.0, its metadata says MIT).
Same 13 labels and image processor as the original.

## Training (2026-11-26)
- Script: `backend/scripts/train_disease.py`, CPU, 10 epochs, best epoch 3 kept (validation 94.1% vs 64.7% for the original).
- Data: 441 photos listed in `data/train/manifest.csv`, all **CC BY 4.0**, none in the eval set:
  - John Innes Centre wheat disease images, Long et al. 2023: https://zenodo.org/records/7573133
  - RiceLeafBD (Sylhet/Dhaka): https://data.mendeley.com/datasets/kx9rx8p2mz
  - RiceLeafDisease-BD5: https://data.mendeley.com/datasets/sjkptpgv79
  - CoSEV cotton leaves (used as "Invalid", i.e. not wheat/rice): https://data.mendeley.com/datasets/y7544ghy3y
  - SoilClass soil photos (used as "Invalid"): https://data.mendeley.com/datasets/6mx34nshm4
  - Photos were shrunk to 448 px; nothing else was changed.

## Evaluation (data/eval/report.md)
| | original | fine-tuned |
|---|---|---|
| Plain accuracy, 162 test photos | 59.3% | 79.0% |
| Confident answers right / answered (threshold 0.7) | 79.4% / 63.0% | 94.8% / 71.0% |
| Same, 35 photos from 3 sources never used in training | 2 of 35 answered | 66.7% / 34.3% |

Known weak spot: wheat leaves photographed on black cloth (IARI dataset) are still mostly wrong.
