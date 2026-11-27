<!-- leaf-eval start -->

# Leaf check evaluation (Phase 2, 2026-11-27)

Run on a stratified random SAMPLE of 30 of the 162 test photos (4 per class + 6 reject photos, seed 7). Gemini model `gemini-3.5-flash-lite`, disease model `crop_leaf_diseases_vit_ft`, threshold 0.7. New Gemini calls this run: 0; Gemini failures (after 1 retry): 0. Run time 4 s.

Internet photos only (no own phone photos yet). Small sample: each % here moves a lot with one photo.

## Summary

| | sample (n) | unseen (n) |
|---|---|---|
| Gemini alone: accuracy (6 labels + reject) | 73.3% (30) | 40.0% (5) |
| Model alone: crop-restricted accuracy (leaf photos) | 83.3% (30) | 40.0% (5) |
| Model alone, app gate t=0.7: precision | 94.4% right of 18 answered (30) | 100.0% right of 1 answered (5) |
| **Combined: confident + healthy answers right** | 100.0% right of 13 answered (30) | 100.0% right of 1 answered (5) |
| Combined: share answered (confident or healthy) | 43.3% (30) | 20.0% (5) |
| Combined: not_sure rate | 36.7% (30) | 80.0% (5) |
| Combined: retake rate | 20.0% (30) | 0.0% (5) |
| Reject photos (soil, other crops) NOT answered | 6 of 6 (30) | 0 of 0 (5) |

## Per class (combined decision)

| class | n | Gemini right | model in-crop right | confident | healthy | not_sure | retake | answered & right | mean lesion % |
|---|---|---|---|---|---|---|---|---|---|
| W-healthy | 4 | 1 | 4 | 0 | 1 | 3 | 0 | 1 | 19.1 |
| W-yellow | 4 | 4 | 3 | 2 | 0 | 2 | 0 | 2 | 32.2 |
| W-brown | 4 | 1 | 2 | 1 | 0 | 3 | 0 | 1 | 21.2 |
| R-healthy | 4 | 4 | 4 | 0 | 4 | 0 | 0 | 4 | 9.1 |
| R-brownspot | 4 | 2 | 3 | 1 | 0 | 3 | 0 | 1 | 12.7 |
| R-blast | 4 | 4 | 4 | 4 | 0 | 0 | 0 | 4 | 1.4 |
| REJECT | 6 | 6 | - | 0 | 0 | 0 | 6 | 0 | 0.0 |

## Wrong confident answers and Gemini failures

None in this sample.

Disagreements between model and Gemini become not_sure by design (the farmer is told to ask the officer).
lesion % = yellow/brown share of green+yellow/brown pixels (OpenCV colour rule, not a trained measure).

<!-- leaf-eval end -->

---

# Disease model evaluation: original vs fine-tuned (2026-11-26)

Test set: 162 CC BY 4.0 internet photos (25 per class + 12 that should be rejected), none used for training.
**unseen** = the 35 of them from 3 sources (iari, rl06b, rl06h) that were never used for training: the most honest number.
No own phone photos yet. Full reports: `report_original.md`, `report_finetuned.md` (below).

| | original | fine-tuned |
|---|---|---|
| Plain accuracy, all 162 | 59.3% | **79.0%** |
| Crop-restricted accuracy, all 162 | 61.7% | **85.2%** |
| Plain accuracy, unseen 35 | 5.7% | **22.9%** |
| Crop-restricted accuracy, unseen 35 | 28.6% | **48.6%** |
| App rule (gate), threshold 0.7: confident answers right / photos answered, all 162 | 79.4% / 63.0% | **94.8% / 71.0%** |
| Same, unseen 35 | 2 of 35 answered | **66.7% / 34.3%** |
| Model's top label on the wrong crop (crop confusion) | 22.7% | **14.0%** |

Chosen: fine-tuned model, full image, no TTA, threshold 0.7 (saved in `backend/config.py`).
TTA and centre crop changed only 1 to 3 photos either way.

Still weak: wheat leaves on black cloth (IARI, 0/10 brown rust) and RiceLeaf-06 brown spot (3/10).
Same-source test photos can be near-duplicates of training photos (burst shots), so the "all 162" numbers are
optimistic; the unseen and (future) own-photo numbers are the ones to quote.

---

# Disease model evaluation

Model: `crop_leaf_diseases_vit_ft` | images: 162 | run time 29 s

Group **unseen** = internet photos from sources never used for fine-tuning (iari, rl06b, rl06h).

Public (internet) images may overlap the model's training data, so trust the **own** numbers more.

## Images per class

| class | internet | own |
|---|---|---|
| W-healthy | 25 | 0 |
| W-yellow | 25 | 0 |
| W-brown | 25 | 0 |
| R-healthy | 25 | 0 |
| R-brownspot | 25 | 0 |
| R-blast | 25 | 0 |
| REJECT | 12 | 0 |

## Variant comparison

Accuracy over the 6 wheat/rice classes + REJECT. 'acc@0.6' = accuracy on images whose confidence is at least 0.6, and 'cov@0.6' = share of images that pass.

| variant | group | n | accuracy | macro recall | crop confusion | acc@0.6 | cov@0.6 |
|---|---|---|---|---|---|---|---|
| full/no-tta/plain | internet | 162 | 79.0% | 80.0% | 14.0% | 88.8% | 82.7% |
| full/no-tta/plain | unseen | 35 | 22.9% | 32.5% | 57.1% | 42.1% | 54.3% |
| full/no-tta/plain | all | 162 | 79.0% | 80.0% | 14.0% | 88.8% | 82.7% |
| full/no-tta/crop | internet | 162 | 85.2% | 85.7% | 14.0% | 87.8% | 91.4% |
| full/no-tta/crop | unseen | 35 | 48.6% | 55.0% | 57.1% | 51.7% | 82.9% |
| full/no-tta/crop | all | 162 | 85.2% | 85.7% | 14.0% | 87.8% | 91.4% |
| full/no-tta/gate | internet | 162 | 79.6% | 81.1% | 14.0% | 93.4% | 74.7% |
| full/no-tta/gate | unseen | 35 | 22.9% | 32.5% | 57.1% | 61.5% | 37.1% |
| full/no-tta/gate | all | 162 | 79.6% | 81.1% | 14.0% | 93.4% | 74.7% |
| full/tta/plain | internet | 162 | 79.6% | 80.5% | 14.0% | 88.2% | 84.0% |
| full/tta/plain | unseen | 35 | 22.9% | 32.5% | 57.1% | 36.8% | 54.3% |
| full/tta/plain | all | 162 | 79.6% | 80.5% | 14.0% | 88.2% | 84.0% |
| full/tta/crop | internet | 162 | 85.2% | 85.7% | 14.0% | 87.2% | 92.0% |
| full/tta/crop | unseen | 35 | 45.7% | 52.5% | 57.1% | 50.0% | 80.0% |
| full/tta/crop | all | 162 | 85.2% | 85.7% | 14.0% | 87.2% | 92.0% |
| full/tta/gate | internet | 162 | 80.2% | 81.7% | 14.0% | 92.7% | 75.9% |
| full/tta/gate | unseen | 35 | 22.9% | 32.5% | 57.1% | 61.5% | 37.1% |
| full/tta/gate | all | 162 | 80.2% | 81.7% | 14.0% | 92.7% | 75.9% |
| center/no-tta/plain | internet | 162 | 76.5% | 77.7% | 14.7% | 87.5% | 79.0% |
| center/no-tta/plain | unseen | 35 | 22.9% | 32.5% | 57.1% | 38.9% | 51.4% |
| center/no-tta/plain | all | 162 | 76.5% | 77.7% | 14.7% | 87.5% | 79.0% |
| center/no-tta/crop | internet | 162 | 82.7% | 83.4% | 14.7% | 87.9% | 87.0% |
| center/no-tta/crop | unseen | 35 | 48.6% | 55.0% | 57.1% | 50.0% | 74.3% |
| center/no-tta/crop | all | 162 | 82.7% | 83.4% | 14.7% | 87.9% | 87.0% |
| center/no-tta/gate | internet | 162 | 77.2% | 78.9% | 14.7% | 92.2% | 71.0% |
| center/no-tta/gate | unseen | 35 | 22.9% | 32.5% | 57.1% | 58.3% | 34.3% |
| center/no-tta/gate | all | 162 | 77.2% | 78.9% | 14.7% | 92.2% | 71.0% |
| center/tta/plain | internet | 162 | 76.5% | 77.7% | 14.7% | 87.9% | 81.5% |
| center/tta/plain | unseen | 35 | 22.9% | 32.5% | 57.1% | 41.2% | 48.6% |
| center/tta/plain | all | 162 | 76.5% | 77.7% | 14.7% | 87.9% | 81.5% |
| center/tta/crop | internet | 162 | 82.1% | 82.8% | 14.7% | 87.0% | 90.1% |
| center/tta/crop | unseen | 35 | 45.7% | 52.5% | 57.1% | 50.0% | 80.0% |
| center/tta/crop | all | 162 | 82.1% | 82.8% | 14.7% | 87.0% | 90.1% |
| center/tta/gate | internet | 162 | 77.2% | 78.9% | 14.7% | 91.6% | 73.5% |
| center/tta/gate | unseen | 35 | 22.9% | 32.5% | 57.1% | 61.5% | 37.1% |
| center/tta/gate | all | 162 | 77.2% | 78.9% | 14.7% | 91.6% | 73.5% |

## Accuracy per source dataset (correct / images)

| class | source | full/no-tta/plain | full/no-tta/crop | full/no-tta/gate | full/tta/plain | full/tta/crop | full/tta/gate | center/no-tta/plain | center/no-tta/crop | center/no-tta/gate | center/tta/plain | center/tta/crop | center/tta/gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| REJECT | cosev | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| REJECT | soilclass | 1/2 | 1/2 | 2/2 | 1/2 | 1/2 | 2/2 | 1/2 | 1/2 | 2/2 | 1/2 | 1/2 | 2/2 |
| REJECT | soilmoist | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| R-brownspot | riceleafbd | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 14/15 | 14/15 | 14/15 |
| R-brownspot | rl06b | 3/10 | 3/10 | 3/10 | 3/10 | 3/10 | 3/10 | 3/10 | 3/10 | 3/10 | 3/10 | 3/10 | 3/10 |
| R-healthy | bd5 | 9/10 | 9/10 | 9/10 | 9/10 | 9/10 | 9/10 | 9/10 | 9/10 | 9/10 | 9/10 | 9/10 | 9/10 |
| R-healthy | riceleafbd | 9/10 | 10/10 | 9/10 | 9/10 | 10/10 | 9/10 | 9/10 | 10/10 | 9/10 | 9/10 | 10/10 | 9/10 |
| R-healthy | rl06h | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| R-blast | bd5 | 23/25 | 23/25 | 23/25 | 24/25 | 24/25 | 24/25 | 23/25 | 23/25 | 23/25 | 24/25 | 24/25 | 24/25 |
| W-brown | iari | 0/10 | 1/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 1/10 | 0/10 | 0/10 | 1/10 | 0/10 |
| W-brown | jic | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 14/15 | 14/15 | 14/15 | 14/15 | 14/15 | 14/15 |
| W-healthy | iari | 0/10 | 8/10 | 0/10 | 0/10 | 8/10 | 0/10 | 0/10 | 8/10 | 0/10 | 0/10 | 7/10 | 0/10 |
| W-healthy | jic | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 14/15 | 14/15 | 14/15 | 14/15 | 14/15 | 14/15 |
| W-yellow | jic | 23/25 | 23/25 | 23/25 | 23/25 | 23/25 | 23/25 | 21/25 | 21/25 | 21/25 | 21/25 | 21/25 | 21/25 |

## Details per variant

### full/no-tta/plain

#### full/no-tta/plain: internet

Images: 162 | accuracy 79.0% | macro recall 80.0% | crop confusion (model's top label on the wrong crop) 14.0%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.8% | 60.0% |
| W-yellow | 25 | 100.0% | 92.0% |
| W-brown | 25 | 83.3% | 60.0% |
| R-healthy | 25 | 67.6% | 92.0% |
| R-brownspot | 25 | 81.8% | 72.0% |
| R-blast | 25 | 62.2% | 92.0% |
| REJECT | 12 | 91.7% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 15 | 0 | 0 | 9 | 1 | 0 | 0 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 2 | 7 | 1 |
| R-healthy | 1 | 0 | 0 | 23 | 1 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 94.4% | 83.0% | 153 |
| 0.5 | 88.9% | 86.8% | 144 |
| 0.6 | 82.7% | 88.8% | 134 |
| 0.7 | 74.7% | 94.2% | 121 |
| 0.8 | 63.6% | 94.2% | 103 |
| 0.9 | 43.8% | 94.4% | 71 |

#### full/no-tta/plain: unseen

Images: 35 | accuracy 22.9% | macro recall 32.5% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | n/a | 0.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 35.7% | 100.0% |
| R-brownspot | 10 | 50.0% | 30.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 0 | 0 | 0 | 9 | 1 | 0 | 0 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 2 | 7 | 1 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 3 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 77.1% | 29.6% | 27 |
| 0.5 | 60.0% | 38.1% | 21 |
| 0.6 | 54.3% | 42.1% | 19 |
| 0.7 | 31.4% | 54.5% | 11 |
| 0.8 | 28.6% | 60.0% | 10 |
| 0.9 | 14.3% | 40.0% | 5 |

#### full/no-tta/plain: own

No images in this group.

#### full/no-tta/plain: all

Images: 162 | accuracy 79.0% | macro recall 80.0% | crop confusion (model's top label on the wrong crop) 14.0%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.8% | 60.0% |
| W-yellow | 25 | 100.0% | 92.0% |
| W-brown | 25 | 83.3% | 60.0% |
| R-healthy | 25 | 67.6% | 92.0% |
| R-brownspot | 25 | 81.8% | 72.0% |
| R-blast | 25 | 62.2% | 92.0% |
| REJECT | 12 | 91.7% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 15 | 0 | 0 | 9 | 1 | 0 | 0 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 2 | 7 | 1 |
| R-healthy | 1 | 0 | 0 | 23 | 1 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 94.4% | 83.0% | 153 |
| 0.5 | 88.9% | 86.8% | 144 |
| 0.6 | 82.7% | 88.8% | 134 |
| 0.7 | 74.7% | 94.2% | 121 |
| 0.8 | 63.6% | 94.2% | 103 |
| 0.9 | 43.8% | 94.4% | 71 |

### full/no-tta/crop

#### full/no-tta/crop: internet

Images: 162 | accuracy 85.2% | macro recall 85.7% | crop confusion (model's top label on the wrong crop) 14.0%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 100.0% | 92.0% |
| W-yellow | 25 | 67.6% | 92.0% |
| W-brown | 25 | 88.9% | 64.0% |
| R-healthy | 25 | 92.3% | 96.0% |
| R-brownspot | 25 | 94.7% | 72.0% |
| R-blast | 25 | 74.2% | 92.0% |
| REJECT | 12 | 100.0% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 23 | 2 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 9 | 16 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 24 | 1 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 1 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 100.0% | 85.2% | 162 |
| 0.5 | 98.8% | 86.2% | 160 |
| 0.6 | 91.4% | 87.8% | 148 |
| 0.7 | 82.7% | 91.0% | 134 |
| 0.8 | 75.9% | 92.7% | 123 |
| 0.9 | 60.5% | 94.9% | 98 |

#### full/no-tta/crop: unseen

Images: 35 | accuracy 48.6% | macro recall 55.0% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | 100.0% | 80.0% |
| W-yellow | 0 | 0.0% | n/a |
| W-brown | 10 | 100.0% | 10.0% |
| R-healthy | 5 | 100.0% | 100.0% |
| R-brownspot | 10 | 100.0% | 30.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | n/a | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 8 | 2 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 9 | 1 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 3 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 100.0% | 48.6% | 35 |
| 0.5 | 97.1% | 50.0% | 34 |
| 0.6 | 82.9% | 51.7% | 29 |
| 0.7 | 57.1% | 55.0% | 20 |
| 0.8 | 45.7% | 56.2% | 16 |
| 0.9 | 31.4% | 63.6% | 11 |

#### full/no-tta/crop: own

No images in this group.

#### full/no-tta/crop: all

Images: 162 | accuracy 85.2% | macro recall 85.7% | crop confusion (model's top label on the wrong crop) 14.0%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 100.0% | 92.0% |
| W-yellow | 25 | 67.6% | 92.0% |
| W-brown | 25 | 88.9% | 64.0% |
| R-healthy | 25 | 92.3% | 96.0% |
| R-brownspot | 25 | 94.7% | 72.0% |
| R-blast | 25 | 74.2% | 92.0% |
| REJECT | 12 | 100.0% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 23 | 2 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 9 | 16 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 24 | 1 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 1 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 100.0% | 85.2% | 162 |
| 0.5 | 98.8% | 86.2% | 160 |
| 0.6 | 91.4% | 87.8% | 148 |
| 0.7 | 82.7% | 91.0% | 134 |
| 0.8 | 75.9% | 92.7% | 123 |
| 0.9 | 60.5% | 94.9% | 98 |

### full/no-tta/gate

#### full/no-tta/gate: internet

Images: 162 | accuracy 79.6% | macro recall 81.1% | crop confusion (model's top label on the wrong crop) 14.0%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 100.0% | 60.0% |
| W-yellow | 25 | 100.0% | 92.0% |
| W-brown | 25 | 88.2% | 60.0% |
| R-healthy | 25 | 92.0% | 92.0% |
| R-brownspot | 25 | 94.7% | 72.0% |
| R-blast | 25 | 76.7% | 92.0% |
| REJECT | 12 | 36.4% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 15 | 0 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 0 | 1 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 79.6% | 90.7% | 129 |
| 0.5 | 79.0% | 91.4% | 128 |
| 0.6 | 74.7% | 93.4% | 121 |
| 0.7 | 71.0% | 94.8% | 115 |
| 0.8 | 67.9% | 94.5% | 110 |
| 0.9 | 56.2% | 96.7% | 91 |

#### full/no-tta/gate: unseen

Images: 35 | accuracy 22.9% | macro recall 32.5% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | n/a | 0.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 100.0% | 100.0% |
| R-brownspot | 10 | 100.0% | 30.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 3 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 42.9% | 53.3% | 15 |
| 0.5 | 42.9% | 53.3% | 15 |
| 0.6 | 37.1% | 61.5% | 13 |
| 0.7 | 34.3% | 66.7% | 12 |
| 0.8 | 34.3% | 66.7% | 12 |
| 0.9 | 25.7% | 77.8% | 9 |

#### full/no-tta/gate: own

No images in this group.

#### full/no-tta/gate: all

Images: 162 | accuracy 79.6% | macro recall 81.1% | crop confusion (model's top label on the wrong crop) 14.0%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 100.0% | 60.0% |
| W-yellow | 25 | 100.0% | 92.0% |
| W-brown | 25 | 88.2% | 60.0% |
| R-healthy | 25 | 92.0% | 92.0% |
| R-brownspot | 25 | 94.7% | 72.0% |
| R-blast | 25 | 76.7% | 92.0% |
| REJECT | 12 | 36.4% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 15 | 0 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 0 | 1 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 79.6% | 90.7% | 129 |
| 0.5 | 79.0% | 91.4% | 128 |
| 0.6 | 74.7% | 93.4% | 121 |
| 0.7 | 71.0% | 94.8% | 115 |
| 0.8 | 67.9% | 94.5% | 110 |
| 0.9 | 56.2% | 96.7% | 91 |

### full/tta/plain

#### full/tta/plain: internet

Images: 162 | accuracy 79.6% | macro recall 80.5% | crop confusion (model's top label on the wrong crop) 14.0%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.8% | 60.0% |
| W-yellow | 25 | 100.0% | 92.0% |
| W-brown | 25 | 83.3% | 60.0% |
| R-healthy | 25 | 69.7% | 92.0% |
| R-brownspot | 25 | 85.7% | 72.0% |
| R-blast | 25 | 60.0% | 96.0% |
| REJECT | 12 | 100.0% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 15 | 0 | 0 | 9 | 1 | 0 | 0 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 1 | 9 | 0 |
| R-healthy | 1 | 0 | 0 | 23 | 1 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 95.7% | 82.6% | 155 |
| 0.5 | 90.7% | 85.0% | 147 |
| 0.6 | 84.0% | 88.2% | 136 |
| 0.7 | 73.5% | 92.4% | 119 |
| 0.8 | 63.0% | 94.1% | 102 |
| 0.9 | 43.8% | 95.8% | 71 |

#### full/tta/plain: unseen

Images: 35 | accuracy 22.9% | macro recall 32.5% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | n/a | 0.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 35.7% | 100.0% |
| R-brownspot | 10 | 60.0% | 30.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | n/a | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 0 | 0 | 0 | 9 | 1 | 0 | 0 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 1 | 9 | 0 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 3 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 82.9% | 27.6% | 29 |
| 0.5 | 68.6% | 33.3% | 24 |
| 0.6 | 54.3% | 36.8% | 19 |
| 0.7 | 37.1% | 46.2% | 13 |
| 0.8 | 22.9% | 37.5% | 8 |
| 0.9 | 14.3% | 40.0% | 5 |

#### full/tta/plain: own

No images in this group.

#### full/tta/plain: all

Images: 162 | accuracy 79.6% | macro recall 80.5% | crop confusion (model's top label on the wrong crop) 14.0%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.8% | 60.0% |
| W-yellow | 25 | 100.0% | 92.0% |
| W-brown | 25 | 83.3% | 60.0% |
| R-healthy | 25 | 69.7% | 92.0% |
| R-brownspot | 25 | 85.7% | 72.0% |
| R-blast | 25 | 60.0% | 96.0% |
| REJECT | 12 | 100.0% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 15 | 0 | 0 | 9 | 1 | 0 | 0 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 1 | 9 | 0 |
| R-healthy | 1 | 0 | 0 | 23 | 1 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 95.7% | 82.6% | 155 |
| 0.5 | 90.7% | 85.0% | 147 |
| 0.6 | 84.0% | 88.2% | 136 |
| 0.7 | 73.5% | 92.4% | 119 |
| 0.8 | 63.0% | 94.1% | 102 |
| 0.9 | 43.8% | 95.8% | 71 |

### full/tta/crop

#### full/tta/crop: internet

Images: 162 | accuracy 85.2% | macro recall 85.7% | crop confusion (model's top label on the wrong crop) 14.0%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 95.8% | 92.0% |
| W-yellow | 25 | 67.6% | 92.0% |
| W-brown | 25 | 88.2% | 60.0% |
| R-healthy | 25 | 96.0% | 96.0% |
| R-brownspot | 25 | 94.7% | 72.0% |
| R-blast | 25 | 75.0% | 96.0% |
| REJECT | 12 | 100.0% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 23 | 2 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 9 | 15 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 24 | 1 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 1 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 99.4% | 85.7% | 161 |
| 0.5 | 97.5% | 86.1% | 158 |
| 0.6 | 92.0% | 87.2% | 149 |
| 0.7 | 84.6% | 89.1% | 137 |
| 0.8 | 72.2% | 94.0% | 117 |
| 0.9 | 59.9% | 95.9% | 97 |

#### full/tta/crop: unseen

Images: 35 | accuracy 45.7% | macro recall 52.5% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | 88.9% | 80.0% |
| W-yellow | 0 | 0.0% | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 100.0% | 100.0% |
| R-brownspot | 10 | 100.0% | 30.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | n/a | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 8 | 2 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 9 | 0 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 3 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 97.1% | 47.1% | 34 |
| 0.5 | 94.3% | 48.5% | 33 |
| 0.6 | 80.0% | 50.0% | 28 |
| 0.7 | 65.7% | 47.8% | 23 |
| 0.8 | 40.0% | 57.1% | 14 |
| 0.9 | 28.6% | 70.0% | 10 |

#### full/tta/crop: own

No images in this group.

#### full/tta/crop: all

Images: 162 | accuracy 85.2% | macro recall 85.7% | crop confusion (model's top label on the wrong crop) 14.0%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 95.8% | 92.0% |
| W-yellow | 25 | 67.6% | 92.0% |
| W-brown | 25 | 88.2% | 60.0% |
| R-healthy | 25 | 96.0% | 96.0% |
| R-brownspot | 25 | 94.7% | 72.0% |
| R-blast | 25 | 75.0% | 96.0% |
| REJECT | 12 | 100.0% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 23 | 2 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 9 | 15 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 24 | 1 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 1 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 99.4% | 85.7% | 161 |
| 0.5 | 97.5% | 86.1% | 158 |
| 0.6 | 92.0% | 87.2% | 149 |
| 0.7 | 84.6% | 89.1% | 137 |
| 0.8 | 72.2% | 94.0% | 117 |
| 0.9 | 59.9% | 95.9% | 97 |

### full/tta/gate

#### full/tta/gate: internet

Images: 162 | accuracy 80.2% | macro recall 81.7% | crop confusion (model's top label on the wrong crop) 14.0%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 100.0% | 60.0% |
| W-yellow | 25 | 100.0% | 92.0% |
| W-brown | 25 | 88.2% | 60.0% |
| R-healthy | 25 | 95.8% | 92.0% |
| R-brownspot | 25 | 94.7% | 72.0% |
| R-blast | 25 | 77.4% | 96.0% |
| REJECT | 12 | 36.4% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 15 | 0 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 0 | 1 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 79.6% | 91.5% | 129 |
| 0.5 | 79.0% | 91.4% | 128 |
| 0.6 | 75.9% | 92.7% | 123 |
| 0.7 | 72.2% | 93.2% | 117 |
| 0.8 | 64.8% | 96.2% | 105 |
| 0.9 | 55.6% | 96.7% | 90 |

#### full/tta/gate: unseen

Images: 35 | accuracy 22.9% | macro recall 32.5% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | n/a | 0.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 100.0% | 100.0% |
| R-brownspot | 10 | 100.0% | 30.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 3 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 42.9% | 53.3% | 15 |
| 0.5 | 42.9% | 53.3% | 15 |
| 0.6 | 37.1% | 61.5% | 13 |
| 0.7 | 37.1% | 61.5% | 13 |
| 0.8 | 28.6% | 70.0% | 10 |
| 0.9 | 25.7% | 77.8% | 9 |

#### full/tta/gate: own

No images in this group.

#### full/tta/gate: all

Images: 162 | accuracy 80.2% | macro recall 81.7% | crop confusion (model's top label on the wrong crop) 14.0%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 100.0% | 60.0% |
| W-yellow | 25 | 100.0% | 92.0% |
| W-brown | 25 | 88.2% | 60.0% |
| R-healthy | 25 | 95.8% | 92.0% |
| R-brownspot | 25 | 94.7% | 72.0% |
| R-blast | 25 | 77.4% | 96.0% |
| REJECT | 12 | 36.4% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 15 | 0 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 0 | 1 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 79.6% | 91.5% | 129 |
| 0.5 | 79.0% | 91.4% | 128 |
| 0.6 | 75.9% | 92.7% | 123 |
| 0.7 | 72.2% | 93.2% | 117 |
| 0.8 | 64.8% | 96.2% | 105 |
| 0.9 | 55.6% | 96.7% | 90 |

### center/no-tta/plain

#### center/no-tta/plain: internet

Images: 162 | accuracy 76.5% | macro recall 77.7% | crop confusion (model's top label on the wrong crop) 14.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 87.5% | 56.0% |
| W-yellow | 25 | 100.0% | 84.0% |
| W-brown | 25 | 73.7% | 56.0% |
| R-healthy | 25 | 67.6% | 92.0% |
| R-brownspot | 25 | 85.7% | 72.0% |
| R-blast | 25 | 63.9% | 92.0% |
| REJECT | 12 | 73.3% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 0 | 0 | 9 | 1 | 0 | 1 |
| W-yellow | 0 | 21 | 4 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 0 | 14 | 0 | 1 | 6 | 3 |
| R-healthy | 1 | 0 | 0 | 23 | 1 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 94.4% | 80.4% | 153 |
| 0.5 | 87.7% | 83.8% | 142 |
| 0.6 | 79.0% | 87.5% | 128 |
| 0.7 | 71.0% | 92.2% | 115 |
| 0.8 | 55.6% | 96.7% | 90 |
| 0.9 | 42.6% | 98.6% | 69 |

#### center/no-tta/plain: unseen

Images: 35 | accuracy 22.9% | macro recall 32.5% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | n/a | 0.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 35.7% | 100.0% |
| R-brownspot | 10 | 60.0% | 30.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 0 | 0 | 0 | 9 | 1 | 0 | 0 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 1 | 6 | 3 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 3 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 77.1% | 29.6% | 27 |
| 0.5 | 60.0% | 33.3% | 21 |
| 0.6 | 51.4% | 38.9% | 18 |
| 0.7 | 34.3% | 58.3% | 12 |
| 0.8 | 22.9% | 75.0% | 8 |
| 0.9 | 14.3% | 80.0% | 5 |

#### center/no-tta/plain: own

No images in this group.

#### center/no-tta/plain: all

Images: 162 | accuracy 76.5% | macro recall 77.7% | crop confusion (model's top label on the wrong crop) 14.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 87.5% | 56.0% |
| W-yellow | 25 | 100.0% | 84.0% |
| W-brown | 25 | 73.7% | 56.0% |
| R-healthy | 25 | 67.6% | 92.0% |
| R-brownspot | 25 | 85.7% | 72.0% |
| R-blast | 25 | 63.9% | 92.0% |
| REJECT | 12 | 73.3% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 0 | 0 | 9 | 1 | 0 | 1 |
| W-yellow | 0 | 21 | 4 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 0 | 14 | 0 | 1 | 6 | 3 |
| R-healthy | 1 | 0 | 0 | 23 | 1 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 94.4% | 80.4% | 153 |
| 0.5 | 87.7% | 83.8% | 142 |
| 0.6 | 79.0% | 87.5% | 128 |
| 0.7 | 71.0% | 92.2% | 115 |
| 0.8 | 55.6% | 96.7% | 90 |
| 0.9 | 42.6% | 98.6% | 69 |

### center/no-tta/crop

#### center/no-tta/crop: internet

Images: 162 | accuracy 82.7% | macro recall 83.4% | crop confusion (model's top label on the wrong crop) 14.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 91.7% | 88.0% |
| W-yellow | 25 | 67.7% | 84.0% |
| W-brown | 25 | 78.9% | 60.0% |
| R-healthy | 25 | 92.3% | 96.0% |
| R-brownspot | 25 | 94.7% | 72.0% |
| R-blast | 25 | 74.2% | 92.0% |
| REJECT | 12 | 91.7% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 22 | 2 | 0 | 0 | 0 | 0 | 1 |
| W-yellow | 0 | 21 | 4 | 0 | 0 | 0 | 0 |
| W-brown | 2 | 8 | 15 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 24 | 1 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 1 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 100.0% | 82.7% | 162 |
| 0.5 | 96.3% | 84.0% | 156 |
| 0.6 | 87.0% | 87.9% | 141 |
| 0.7 | 82.7% | 88.8% | 134 |
| 0.8 | 71.6% | 90.5% | 116 |
| 0.9 | 55.6% | 97.8% | 90 |

#### center/no-tta/crop: unseen

Images: 35 | accuracy 48.6% | macro recall 55.0% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | 88.9% | 80.0% |
| W-yellow | 0 | 0.0% | n/a |
| W-brown | 10 | 100.0% | 10.0% |
| R-healthy | 5 | 100.0% | 100.0% |
| R-brownspot | 10 | 100.0% | 30.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | n/a | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 8 | 2 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 8 | 1 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 3 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 100.0% | 48.6% | 35 |
| 0.5 | 91.4% | 50.0% | 32 |
| 0.6 | 74.3% | 50.0% | 26 |
| 0.7 | 65.7% | 47.8% | 23 |
| 0.8 | 51.4% | 55.6% | 18 |
| 0.9 | 25.7% | 77.8% | 9 |

#### center/no-tta/crop: own

No images in this group.

#### center/no-tta/crop: all

Images: 162 | accuracy 82.7% | macro recall 83.4% | crop confusion (model's top label on the wrong crop) 14.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 91.7% | 88.0% |
| W-yellow | 25 | 67.7% | 84.0% |
| W-brown | 25 | 78.9% | 60.0% |
| R-healthy | 25 | 92.3% | 96.0% |
| R-brownspot | 25 | 94.7% | 72.0% |
| R-blast | 25 | 74.2% | 92.0% |
| REJECT | 12 | 91.7% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 22 | 2 | 0 | 0 | 0 | 0 | 1 |
| W-yellow | 0 | 21 | 4 | 0 | 0 | 0 | 0 |
| W-brown | 2 | 8 | 15 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 24 | 1 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 1 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 100.0% | 82.7% | 162 |
| 0.5 | 96.3% | 84.0% | 156 |
| 0.6 | 87.0% | 87.9% | 141 |
| 0.7 | 82.7% | 88.8% | 134 |
| 0.8 | 71.6% | 90.5% | 116 |
| 0.9 | 55.6% | 97.8% | 90 |

### center/no-tta/gate

#### center/no-tta/gate: internet

Images: 162 | accuracy 77.2% | macro recall 78.9% | crop confusion (model's top label on the wrong crop) 14.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.3% | 56.0% |
| W-yellow | 25 | 100.0% | 84.0% |
| W-brown | 25 | 77.8% | 56.0% |
| R-healthy | 25 | 92.0% | 92.0% |
| R-brownspot | 25 | 94.7% | 72.0% |
| R-blast | 25 | 76.7% | 92.0% |
| REJECT | 12 | 35.3% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 0 | 0 | 0 | 0 | 0 | 11 |
| W-yellow | 0 | 21 | 4 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 0 | 14 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 0 | 1 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 79.0% | 88.3% | 128 |
| 0.5 | 77.2% | 88.8% | 125 |
| 0.6 | 71.0% | 92.2% | 115 |
| 0.7 | 68.5% | 93.7% | 111 |
| 0.8 | 61.1% | 93.9% | 99 |
| 0.9 | 51.2% | 98.8% | 83 |

#### center/no-tta/gate: unseen

Images: 35 | accuracy 22.9% | macro recall 32.5% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | n/a | 0.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 100.0% | 100.0% |
| R-brownspot | 10 | 100.0% | 30.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 3 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 42.9% | 53.3% | 15 |
| 0.5 | 40.0% | 57.1% | 14 |
| 0.6 | 34.3% | 58.3% | 12 |
| 0.7 | 31.4% | 63.6% | 11 |
| 0.8 | 28.6% | 70.0% | 10 |
| 0.9 | 22.9% | 87.5% | 8 |

#### center/no-tta/gate: own

No images in this group.

#### center/no-tta/gate: all

Images: 162 | accuracy 77.2% | macro recall 78.9% | crop confusion (model's top label on the wrong crop) 14.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.3% | 56.0% |
| W-yellow | 25 | 100.0% | 84.0% |
| W-brown | 25 | 77.8% | 56.0% |
| R-healthy | 25 | 92.0% | 92.0% |
| R-brownspot | 25 | 94.7% | 72.0% |
| R-blast | 25 | 76.7% | 92.0% |
| REJECT | 12 | 35.3% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 0 | 0 | 0 | 0 | 0 | 11 |
| W-yellow | 0 | 21 | 4 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 0 | 14 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 0 | 1 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 79.0% | 88.3% | 128 |
| 0.5 | 77.2% | 88.8% | 125 |
| 0.6 | 71.0% | 92.2% | 115 |
| 0.7 | 68.5% | 93.7% | 111 |
| 0.8 | 61.1% | 93.9% | 99 |
| 0.9 | 51.2% | 98.8% | 83 |

### center/tta/plain

#### center/tta/plain: internet

Images: 162 | accuracy 76.5% | macro recall 77.7% | crop confusion (model's top label on the wrong crop) 14.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 87.5% | 56.0% |
| W-yellow | 25 | 100.0% | 84.0% |
| W-brown | 25 | 73.7% | 56.0% |
| R-healthy | 25 | 67.6% | 92.0% |
| R-brownspot | 25 | 85.0% | 68.0% |
| R-blast | 25 | 64.9% | 96.0% |
| REJECT | 12 | 73.3% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 0 | 0 | 8 | 2 | 0 | 1 |
| W-yellow | 0 | 21 | 4 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 0 | 14 | 0 | 0 | 7 | 3 |
| R-healthy | 1 | 0 | 0 | 23 | 1 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 2 | 17 | 6 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 95.1% | 80.5% | 154 |
| 0.5 | 90.1% | 84.2% | 146 |
| 0.6 | 81.5% | 87.9% | 132 |
| 0.7 | 69.8% | 93.8% | 113 |
| 0.8 | 57.4% | 97.8% | 93 |
| 0.9 | 40.1% | 98.5% | 65 |

#### center/tta/plain: unseen

Images: 35 | accuracy 22.9% | macro recall 32.5% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | n/a | 0.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 35.7% | 100.0% |
| R-brownspot | 10 | 60.0% | 30.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 0 | 0 | 0 | 8 | 2 | 0 | 0 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 0 | 7 | 3 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 1 | 3 | 6 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 77.1% | 29.6% | 27 |
| 0.5 | 68.6% | 33.3% | 24 |
| 0.6 | 48.6% | 41.2% | 17 |
| 0.7 | 28.6% | 70.0% | 10 |
| 0.8 | 22.9% | 75.0% | 8 |
| 0.9 | 11.4% | 75.0% | 4 |

#### center/tta/plain: own

No images in this group.

#### center/tta/plain: all

Images: 162 | accuracy 76.5% | macro recall 77.7% | crop confusion (model's top label on the wrong crop) 14.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 87.5% | 56.0% |
| W-yellow | 25 | 100.0% | 84.0% |
| W-brown | 25 | 73.7% | 56.0% |
| R-healthy | 25 | 67.6% | 92.0% |
| R-brownspot | 25 | 85.0% | 68.0% |
| R-blast | 25 | 64.9% | 96.0% |
| REJECT | 12 | 73.3% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 0 | 0 | 8 | 2 | 0 | 1 |
| W-yellow | 0 | 21 | 4 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 0 | 14 | 0 | 0 | 7 | 3 |
| R-healthy | 1 | 0 | 0 | 23 | 1 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 2 | 17 | 6 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 95.1% | 80.5% | 154 |
| 0.5 | 90.1% | 84.2% | 146 |
| 0.6 | 81.5% | 87.9% | 132 |
| 0.7 | 69.8% | 93.8% | 113 |
| 0.8 | 57.4% | 97.8% | 93 |
| 0.9 | 40.1% | 98.5% | 65 |

### center/tta/crop

#### center/tta/crop: internet

Images: 162 | accuracy 82.1% | macro recall 82.8% | crop confusion (model's top label on the wrong crop) 14.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 95.5% | 84.0% |
| W-yellow | 25 | 65.6% | 84.0% |
| W-brown | 25 | 78.9% | 60.0% |
| R-healthy | 25 | 88.9% | 96.0% |
| R-brownspot | 25 | 94.4% | 68.0% |
| R-blast | 25 | 77.4% | 96.0% |
| REJECT | 12 | 84.6% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 21 | 3 | 0 | 0 | 0 | 0 | 1 |
| W-yellow | 0 | 21 | 4 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 8 | 15 | 0 | 0 | 0 | 1 |
| R-healthy | 0 | 0 | 0 | 24 | 1 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 2 | 17 | 6 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 1 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 99.4% | 82.6% | 161 |
| 0.5 | 97.5% | 83.5% | 158 |
| 0.6 | 90.1% | 87.0% | 146 |
| 0.7 | 82.7% | 88.8% | 134 |
| 0.8 | 72.8% | 91.5% | 118 |
| 0.9 | 55.6% | 96.7% | 90 |

#### center/tta/crop: unseen

Images: 35 | accuracy 45.7% | macro recall 52.5% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | 100.0% | 70.0% |
| W-yellow | 0 | 0.0% | n/a |
| W-brown | 10 | 100.0% | 10.0% |
| R-healthy | 5 | 83.3% | 100.0% |
| R-brownspot | 10 | 100.0% | 30.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 7 | 3 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 8 | 1 | 0 | 0 | 0 | 1 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 1 | 3 | 6 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 97.1% | 47.1% | 34 |
| 0.5 | 88.6% | 48.4% | 31 |
| 0.6 | 80.0% | 50.0% | 28 |
| 0.7 | 62.9% | 50.0% | 22 |
| 0.8 | 51.4% | 55.6% | 18 |
| 0.9 | 28.6% | 70.0% | 10 |

#### center/tta/crop: own

No images in this group.

#### center/tta/crop: all

Images: 162 | accuracy 82.1% | macro recall 82.8% | crop confusion (model's top label on the wrong crop) 14.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 95.5% | 84.0% |
| W-yellow | 25 | 65.6% | 84.0% |
| W-brown | 25 | 78.9% | 60.0% |
| R-healthy | 25 | 88.9% | 96.0% |
| R-brownspot | 25 | 94.4% | 68.0% |
| R-blast | 25 | 77.4% | 96.0% |
| REJECT | 12 | 84.6% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 21 | 3 | 0 | 0 | 0 | 0 | 1 |
| W-yellow | 0 | 21 | 4 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 8 | 15 | 0 | 0 | 0 | 1 |
| R-healthy | 0 | 0 | 0 | 24 | 1 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 2 | 17 | 6 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 1 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 99.4% | 82.6% | 161 |
| 0.5 | 97.5% | 83.5% | 158 |
| 0.6 | 90.1% | 87.0% | 146 |
| 0.7 | 82.7% | 88.8% | 134 |
| 0.8 | 72.8% | 91.5% | 118 |
| 0.9 | 55.6% | 96.7% | 90 |

### center/tta/gate

#### center/tta/gate: internet

Images: 162 | accuracy 77.2% | macro recall 78.9% | crop confusion (model's top label on the wrong crop) 14.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.3% | 56.0% |
| W-yellow | 25 | 100.0% | 84.0% |
| W-brown | 25 | 77.8% | 56.0% |
| R-healthy | 25 | 88.5% | 92.0% |
| R-brownspot | 25 | 94.4% | 68.0% |
| R-blast | 25 | 80.0% | 96.0% |
| REJECT | 12 | 35.3% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 0 | 0 | 0 | 0 | 0 | 11 |
| W-yellow | 0 | 21 | 4 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 0 | 14 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 0 | 1 |
| R-brownspot | 0 | 0 | 0 | 2 | 17 | 6 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 79.0% | 88.3% | 128 |
| 0.5 | 78.4% | 89.0% | 127 |
| 0.6 | 73.5% | 91.6% | 119 |
| 0.7 | 69.1% | 92.9% | 112 |
| 0.8 | 61.7% | 95.0% | 100 |
| 0.9 | 51.2% | 97.6% | 83 |

#### center/tta/gate: unseen

Images: 35 | accuracy 22.9% | macro recall 32.5% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | n/a | 0.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 83.3% | 100.0% |
| R-brownspot | 10 | 100.0% | 30.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 1 | 3 | 6 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 42.9% | 53.3% | 15 |
| 0.5 | 40.0% | 57.1% | 14 |
| 0.6 | 37.1% | 61.5% | 13 |
| 0.7 | 31.4% | 63.6% | 11 |
| 0.8 | 28.6% | 70.0% | 10 |
| 0.9 | 25.7% | 77.8% | 9 |

#### center/tta/gate: own

No images in this group.

#### center/tta/gate: all

Images: 162 | accuracy 77.2% | macro recall 78.9% | crop confusion (model's top label on the wrong crop) 14.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.3% | 56.0% |
| W-yellow | 25 | 100.0% | 84.0% |
| W-brown | 25 | 77.8% | 56.0% |
| R-healthy | 25 | 88.5% | 92.0% |
| R-brownspot | 25 | 94.4% | 68.0% |
| R-blast | 25 | 80.0% | 96.0% |
| REJECT | 12 | 35.3% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 0 | 0 | 0 | 0 | 0 | 11 |
| W-yellow | 0 | 21 | 4 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 0 | 14 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 0 | 1 |
| R-brownspot | 0 | 0 | 0 | 2 | 17 | 6 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 79.0% | 88.3% | 128 |
| 0.5 | 78.4% | 89.0% | 127 |
| 0.6 | 73.5% | 91.6% | 119 |
| 0.7 | 69.1% | 92.9% | 112 |
| 0.8 | 61.7% | 95.0% | 100 |
| 0.9 | 51.2% | 97.6% | 83 |

## Mistakes (first variant, for manual review)

| path | truth | predicted | confidence | model top label |
|---|---|---|---|---|
| images/internet/wheat_yellow_rust/jic_YellowRust1600.png | W-yellow | W-brown | 0.91 | Wheat___Brown_Rust |
| images/internet/wheat_yellow_rust/jic_YellowRust4356.png | W-yellow | W-brown | 0.44 | Wheat___Brown_Rust |
| images/internet/wheat_brown_rust/iari_35.jpg | W-brown | R-brownspot | 0.21 | Rice___Brown_Spot |
| images/internet/wheat_brown_rust/iari_26.jpg | W-brown | R-brownspot | 0.35 | Rice___Brown_Spot |
| images/internet/wheat_brown_rust/iari_28.jpg | W-brown | R-blast | 0.41 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_44.jpg | W-brown | R-blast | 0.70 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_19.jpg | W-brown | R-blast | 0.38 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_6.jpg | W-brown | R-blast | 0.38 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_17.jpg | W-brown | R-blast | 0.45 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_36.jpg | W-brown | R-blast | 0.97 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_46.jpg | W-brown | R-blast | 0.79 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_3.jpg | W-brown | REJECT | 0.38 | Corn___Common_Rust |
| images/internet/wheat_healthy/iari_19.jpg | W-healthy | R-brownspot | 0.47 | Rice___Brown_Spot |
| images/internet/wheat_healthy/iari_67.jpg | W-healthy | R-healthy | 0.38 | Rice___Healthy |
| images/internet/wheat_healthy/iari_40.jpg | W-healthy | R-healthy | 0.66 | Rice___Healthy |
| images/internet/wheat_healthy/iari_42.jpg | W-healthy | R-healthy | 0.49 | Rice___Healthy |
| images/internet/wheat_healthy/iari_45.jpg | W-healthy | R-healthy | 0.81 | Rice___Healthy |
| images/internet/wheat_healthy/iari_68.jpg | W-healthy | R-healthy | 0.64 | Rice___Healthy |
| images/internet/wheat_healthy/iari_25.jpg | W-healthy | R-healthy | 0.67 | Rice___Healthy |
| images/internet/wheat_healthy/iari_31.jpg | W-healthy | R-healthy | 0.55 | Rice___Healthy |
| images/internet/wheat_healthy/iari_34.jpg | W-healthy | R-healthy | 0.41 | Rice___Healthy |
| images/internet/wheat_healthy/iari_14.jpg | W-healthy | R-healthy | 0.67 | Rice___Healthy |
| images/internet/rice_healthy/riceleafbd_IMG20231027090205.jpg | R-healthy | W-healthy | 0.53 | Wheat___Healthy |
| images/internet/rice_brown_spot/rl06b_brown_spot_(121).jpg | R-brownspot | R-blast | 0.40 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(63).jpg | R-brownspot | R-blast | 0.36 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(180).jpg | R-brownspot | R-blast | 0.95 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(152).jpg | R-brownspot | R-blast | 0.53 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(70).jpg | R-brownspot | R-blast | 0.92 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(197).jpg | R-brownspot | R-blast | 0.38 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(310).jpg | R-brownspot | R-blast | 0.64 | Rice___Leaf_Blast |
| images/internet/rice_healthy/bd5_IMG_20241031_133852.jpg | R-healthy | R-brownspot | 0.88 | Rice___Brown_Spot |
| images/internet/rice_leaf_blast/bd5_IMG_20241103_120711.jpg | R-blast | R-healthy | 0.64 | Rice___Healthy |
| images/internet/rice_leaf_blast/bd5_IMG_20241103_122532.jpg | R-blast | R-healthy | 0.56 | Rice___Healthy |
| images/internet/negative/soilclass_IMG20231122151409.jpg | REJECT | W-brown | 0.69 | Wheat___Brown_Rust |
