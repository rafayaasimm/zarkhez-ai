# Disease model evaluation

Model: `crop_leaf_diseases_vit_ft2` | images: 162 | run time 48 s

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
| full/no-tta/plain | internet | 162 | 78.4% | 79.4% | 13.3% | 88.2% | 84.0% |
| full/no-tta/plain | unseen | 35 | 22.9% | 32.5% | 57.1% | 26.3% | 54.3% |
| full/no-tta/plain | all | 162 | 78.4% | 79.4% | 13.3% | 88.2% | 84.0% |
| full/no-tta/crop | internet | 162 | 84.6% | 85.1% | 13.3% | 88.2% | 94.4% |
| full/no-tta/crop | unseen | 35 | 51.4% | 57.5% | 57.1% | 54.8% | 88.6% |
| full/no-tta/crop | all | 162 | 84.6% | 85.1% | 13.3% | 88.2% | 94.4% |
| full/no-tta/gate | internet | 162 | 79.0% | 80.6% | 13.3% | 92.7% | 76.5% |
| full/no-tta/gate | unseen | 35 | 22.9% | 32.5% | 57.1% | 57.1% | 40.0% |
| full/no-tta/gate | all | 162 | 79.0% | 80.6% | 13.3% | 92.7% | 76.5% |
| full/tta/plain | internet | 162 | 79.0% | 80.0% | 13.3% | 87.7% | 85.2% |
| full/tta/plain | unseen | 35 | 25.7% | 35.0% | 57.1% | 33.3% | 60.0% |
| full/tta/plain | all | 162 | 79.0% | 80.0% | 13.3% | 87.7% | 85.2% |
| full/tta/crop | internet | 162 | 85.2% | 85.7% | 13.3% | 87.7% | 95.1% |
| full/tta/crop | unseen | 35 | 54.3% | 60.0% | 57.1% | 53.1% | 91.4% |
| full/tta/crop | all | 162 | 85.2% | 85.7% | 13.3% | 87.7% | 95.1% |
| full/tta/gate | internet | 162 | 79.6% | 81.1% | 13.3% | 92.7% | 76.5% |
| full/tta/gate | unseen | 35 | 25.7% | 35.0% | 57.1% | 57.1% | 40.0% |
| full/tta/gate | all | 162 | 79.6% | 81.1% | 13.3% | 92.7% | 76.5% |
| center/no-tta/plain | internet | 162 | 74.7% | 76.0% | 13.3% | 89.2% | 80.2% |
| center/no-tta/plain | unseen | 35 | 20.0% | 30.0% | 57.1% | 38.9% | 51.4% |
| center/no-tta/plain | all | 162 | 74.7% | 76.0% | 13.3% | 89.2% | 80.2% |
| center/no-tta/crop | internet | 162 | 80.2% | 81.1% | 13.3% | 88.3% | 89.5% |
| center/no-tta/crop | unseen | 35 | 45.7% | 52.5% | 57.1% | 55.6% | 77.1% |
| center/no-tta/crop | all | 162 | 80.2% | 81.1% | 13.3% | 88.3% | 89.5% |
| center/no-tta/gate | internet | 162 | 75.3% | 77.1% | 13.3% | 91.6% | 73.5% |
| center/no-tta/gate | unseen | 35 | 20.0% | 30.0% | 57.1% | 53.8% | 37.1% |
| center/no-tta/gate | all | 162 | 75.3% | 77.1% | 13.3% | 91.6% | 73.5% |
| center/tta/plain | internet | 162 | 75.9% | 77.1% | 13.3% | 89.2% | 80.2% |
| center/tta/plain | unseen | 35 | 20.0% | 30.0% | 57.1% | 41.2% | 48.6% |
| center/tta/plain | all | 162 | 75.9% | 77.1% | 13.3% | 89.2% | 80.2% |
| center/tta/crop | internet | 162 | 81.5% | 82.2% | 13.3% | 87.7% | 90.1% |
| center/tta/crop | unseen | 35 | 45.7% | 52.5% | 57.1% | 53.8% | 74.3% |
| center/tta/crop | all | 162 | 81.5% | 82.2% | 13.3% | 87.7% | 90.1% |
| center/tta/gate | internet | 162 | 76.5% | 78.3% | 13.3% | 90.9% | 74.7% |
| center/tta/gate | unseen | 35 | 20.0% | 30.0% | 57.1% | 53.8% | 37.1% |
| center/tta/gate | all | 162 | 76.5% | 78.3% | 13.3% | 90.9% | 74.7% |

## Accuracy per source dataset (correct / images)

| class | source | full/no-tta/plain | full/no-tta/crop | full/no-tta/gate | full/tta/plain | full/tta/crop | full/tta/gate | center/no-tta/plain | center/no-tta/crop | center/no-tta/gate | center/tta/plain | center/tta/crop | center/tta/gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| REJECT | cosev | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |
| REJECT | soilclass | 1/2 | 1/2 | 2/2 | 1/2 | 1/2 | 2/2 | 1/2 | 1/2 | 2/2 | 1/2 | 1/2 | 2/2 |
| REJECT | soilmoist | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 | 4/4 |
| R-brownspot | riceleafbd | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 13/15 | 13/15 | 13/15 | 14/15 | 14/15 | 14/15 |
| R-brownspot | rl06b | 3/10 | 3/10 | 3/10 | 4/10 | 4/10 | 4/10 | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 | 2/10 |
| R-healthy | bd5 | 8/10 | 8/10 | 8/10 | 8/10 | 8/10 | 8/10 | 8/10 | 8/10 | 8/10 | 8/10 | 8/10 | 8/10 |
| R-healthy | riceleafbd | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 | 10/10 |
| R-healthy | rl06h | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 | 5/5 |
| R-blast | bd5 | 23/25 | 23/25 | 23/25 | 24/25 | 24/25 | 24/25 | 23/25 | 23/25 | 23/25 | 24/25 | 24/25 | 24/25 |
| W-brown | iari | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 |
| W-brown | jic | 15/15 | 15/15 | 15/15 | 14/15 | 14/15 | 14/15 | 13/15 | 13/15 | 13/15 | 13/15 | 13/15 | 13/15 |
| W-healthy | iari | 0/10 | 10/10 | 0/10 | 0/10 | 10/10 | 0/10 | 0/10 | 9/10 | 0/10 | 0/10 | 9/10 | 0/10 |
| W-healthy | jic | 14/15 | 14/15 | 14/15 | 14/15 | 14/15 | 14/15 | 14/15 | 14/15 | 14/15 | 14/15 | 14/15 | 14/15 |
| W-yellow | jic | 23/25 | 23/25 | 23/25 | 23/25 | 23/25 | 23/25 | 22/25 | 22/25 | 22/25 | 22/25 | 22/25 | 22/25 |

## Details per variant

### full/no-tta/plain

#### full/no-tta/plain: internet

Images: 162 | accuracy 78.4% | macro recall 79.4% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 100.0% | 56.0% |
| W-yellow | 25 | 95.8% | 92.0% |
| W-brown | 25 | 83.3% | 60.0% |
| R-healthy | 25 | 67.6% | 92.0% |
| R-brownspot | 25 | 90.0% | 72.0% |
| R-blast | 25 | 57.5% | 92.0% |
| REJECT | 12 | 91.7% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 1 | 0 | 9 | 0 | 1 | 0 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 1 | 8 | 1 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 95.7% | 81.9% | 155 |
| 0.5 | 92.6% | 83.3% | 150 |
| 0.6 | 84.0% | 88.2% | 136 |
| 0.7 | 74.1% | 91.7% | 120 |
| 0.8 | 63.6% | 93.2% | 103 |
| 0.9 | 46.3% | 96.0% | 75 |

#### full/no-tta/plain: unseen

Images: 35 | accuracy 22.9% | macro recall 32.5% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | n/a | 0.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 35.7% | 100.0% |
| R-brownspot | 10 | 75.0% | 30.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 0 | 0 | 0 | 9 | 0 | 1 | 0 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 1 | 8 | 1 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 3 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 80.0% | 28.6% | 28 |
| 0.5 | 74.3% | 30.8% | 26 |
| 0.6 | 54.3% | 26.3% | 19 |
| 0.7 | 34.3% | 25.0% | 12 |
| 0.8 | 22.9% | 25.0% | 8 |
| 0.9 | 14.3% | 40.0% | 5 |

#### full/no-tta/plain: own

No images in this group.

#### full/no-tta/plain: all

Images: 162 | accuracy 78.4% | macro recall 79.4% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 100.0% | 56.0% |
| W-yellow | 25 | 95.8% | 92.0% |
| W-brown | 25 | 83.3% | 60.0% |
| R-healthy | 25 | 67.6% | 92.0% |
| R-brownspot | 25 | 90.0% | 72.0% |
| R-blast | 25 | 57.5% | 92.0% |
| REJECT | 12 | 91.7% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 1 | 0 | 9 | 0 | 1 | 0 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 1 | 8 | 1 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 95.7% | 81.9% | 155 |
| 0.5 | 92.6% | 83.3% | 150 |
| 0.6 | 84.0% | 88.2% | 136 |
| 0.7 | 74.1% | 91.7% | 120 |
| 0.8 | 63.6% | 93.2% | 103 |
| 0.9 | 46.3% | 96.0% | 75 |

### full/no-tta/crop

#### full/no-tta/crop: internet

Images: 162 | accuracy 84.6% | macro recall 85.1% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 100.0% | 96.0% |
| W-yellow | 25 | 67.6% | 92.0% |
| W-brown | 25 | 88.2% | 60.0% |
| R-healthy | 25 | 92.0% | 92.0% |
| R-brownspot | 25 | 94.7% | 72.0% |
| R-blast | 25 | 71.9% | 92.0% |
| REJECT | 12 | 100.0% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 24 | 1 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 10 | 15 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 1 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 100.0% | 84.6% | 162 |
| 0.5 | 98.1% | 85.5% | 159 |
| 0.6 | 94.4% | 88.2% | 153 |
| 0.7 | 85.2% | 92.0% | 138 |
| 0.8 | 75.9% | 93.5% | 123 |
| 0.9 | 61.7% | 95.0% | 100 |

#### full/no-tta/crop: unseen

Images: 35 | accuracy 51.4% | macro recall 57.5% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | 100.0% | 100.0% |
| W-yellow | 0 | 0.0% | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 100.0% | 100.0% |
| R-brownspot | 10 | 100.0% | 30.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | n/a | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 3 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 100.0% | 51.4% | 35 |
| 0.5 | 97.1% | 52.9% | 34 |
| 0.6 | 88.6% | 54.8% | 31 |
| 0.7 | 62.9% | 63.6% | 22 |
| 0.8 | 51.4% | 61.1% | 18 |
| 0.9 | 20.0% | 42.9% | 7 |

#### full/no-tta/crop: own

No images in this group.

#### full/no-tta/crop: all

Images: 162 | accuracy 84.6% | macro recall 85.1% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 100.0% | 96.0% |
| W-yellow | 25 | 67.6% | 92.0% |
| W-brown | 25 | 88.2% | 60.0% |
| R-healthy | 25 | 92.0% | 92.0% |
| R-brownspot | 25 | 94.7% | 72.0% |
| R-blast | 25 | 71.9% | 92.0% |
| REJECT | 12 | 100.0% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 24 | 1 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 10 | 15 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 1 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 100.0% | 84.6% | 162 |
| 0.5 | 98.1% | 85.5% | 159 |
| 0.6 | 94.4% | 88.2% | 153 |
| 0.7 | 85.2% | 92.0% | 138 |
| 0.8 | 75.9% | 93.5% | 123 |
| 0.9 | 61.7% | 95.0% | 100 |

### full/no-tta/gate

#### full/no-tta/gate: internet

Images: 162 | accuracy 79.0% | macro recall 80.6% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 100.0% | 56.0% |
| W-yellow | 25 | 95.8% | 92.0% |
| W-brown | 25 | 88.2% | 60.0% |
| R-healthy | 25 | 92.0% | 92.0% |
| R-brownspot | 25 | 94.7% | 72.0% |
| R-blast | 25 | 74.2% | 92.0% |
| REJECT | 12 | 37.5% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 1 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 80.2% | 89.2% | 130 |
| 0.5 | 79.0% | 89.8% | 128 |
| 0.6 | 76.5% | 92.7% | 124 |
| 0.7 | 72.8% | 94.1% | 118 |
| 0.8 | 67.3% | 94.5% | 109 |
| 0.9 | 59.3% | 95.8% | 96 |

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
| 0.6 | 40.0% | 57.1% | 14 |
| 0.7 | 37.1% | 61.5% | 13 |
| 0.8 | 34.3% | 58.3% | 12 |
| 0.9 | 17.1% | 50.0% | 6 |

#### full/no-tta/gate: own

No images in this group.

#### full/no-tta/gate: all

Images: 162 | accuracy 79.0% | macro recall 80.6% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 100.0% | 56.0% |
| W-yellow | 25 | 95.8% | 92.0% |
| W-brown | 25 | 88.2% | 60.0% |
| R-healthy | 25 | 92.0% | 92.0% |
| R-brownspot | 25 | 94.7% | 72.0% |
| R-blast | 25 | 74.2% | 92.0% |
| REJECT | 12 | 37.5% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 1 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 18 | 7 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 80.2% | 89.2% | 130 |
| 0.5 | 79.0% | 89.8% | 128 |
| 0.6 | 76.5% | 92.7% | 124 |
| 0.7 | 72.8% | 94.1% | 118 |
| 0.8 | 67.3% | 94.5% | 109 |
| 0.9 | 59.3% | 95.8% | 96 |

### full/tta/plain

#### full/tta/plain: internet

Images: 162 | accuracy 79.0% | macro recall 80.0% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.3% | 56.0% |
| W-yellow | 25 | 95.8% | 92.0% |
| W-brown | 25 | 82.4% | 56.0% |
| R-healthy | 25 | 71.9% | 92.0% |
| R-brownspot | 25 | 90.5% | 76.0% |
| R-blast | 25 | 58.5% | 96.0% |
| REJECT | 12 | 91.7% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 1 | 0 | 8 | 1 | 0 | 1 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 0 | 14 | 0 | 0 | 10 | 0 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 19 | 6 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 96.9% | 81.5% | 157 |
| 0.5 | 92.6% | 84.0% | 150 |
| 0.6 | 85.2% | 87.7% | 138 |
| 0.7 | 72.8% | 91.5% | 118 |
| 0.8 | 62.3% | 95.0% | 101 |
| 0.9 | 45.1% | 97.3% | 73 |

#### full/tta/plain: unseen

Images: 35 | accuracy 25.7% | macro recall 35.0% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | n/a | 0.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 38.5% | 100.0% |
| R-brownspot | 10 | 80.0% | 40.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 0 | 0 | 0 | 8 | 1 | 0 | 1 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 4 | 6 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 85.7% | 30.0% | 30 |
| 0.5 | 74.3% | 30.8% | 26 |
| 0.6 | 60.0% | 33.3% | 21 |
| 0.7 | 37.1% | 30.8% | 13 |
| 0.8 | 20.0% | 28.6% | 7 |
| 0.9 | 11.4% | 50.0% | 4 |

#### full/tta/plain: own

No images in this group.

#### full/tta/plain: all

Images: 162 | accuracy 79.0% | macro recall 80.0% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.3% | 56.0% |
| W-yellow | 25 | 95.8% | 92.0% |
| W-brown | 25 | 82.4% | 56.0% |
| R-healthy | 25 | 71.9% | 92.0% |
| R-brownspot | 25 | 90.5% | 76.0% |
| R-blast | 25 | 58.5% | 96.0% |
| REJECT | 12 | 91.7% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 1 | 0 | 8 | 1 | 0 | 1 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 0 | 14 | 0 | 0 | 10 | 0 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 19 | 6 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 96.9% | 81.5% | 157 |
| 0.5 | 92.6% | 84.0% | 150 |
| 0.6 | 85.2% | 87.7% | 138 |
| 0.7 | 72.8% | 91.5% | 118 |
| 0.8 | 62.3% | 95.0% | 101 |
| 0.9 | 45.1% | 97.3% | 73 |

### full/tta/crop

#### full/tta/crop: internet

Images: 162 | accuracy 85.2% | macro recall 85.7% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 96.0% | 96.0% |
| W-yellow | 25 | 67.6% | 92.0% |
| W-brown | 25 | 87.5% | 56.0% |
| R-healthy | 25 | 95.8% | 92.0% |
| R-brownspot | 25 | 95.0% | 76.0% |
| R-blast | 25 | 75.0% | 96.0% |
| REJECT | 12 | 100.0% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 24 | 1 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 10 | 14 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 19 | 6 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 1 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 100.0% | 85.2% | 162 |
| 0.5 | 98.1% | 85.5% | 159 |
| 0.6 | 95.1% | 87.7% | 154 |
| 0.7 | 87.7% | 89.4% | 142 |
| 0.8 | 74.7% | 92.6% | 121 |
| 0.9 | 59.9% | 97.9% | 97 |

#### full/tta/crop: unseen

Images: 35 | accuracy 54.3% | macro recall 60.0% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | 100.0% | 100.0% |
| W-yellow | 0 | 0.0% | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 100.0% | 100.0% |
| R-brownspot | 10 | 100.0% | 40.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | n/a | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 4 | 6 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 100.0% | 54.3% | 35 |
| 0.5 | 94.3% | 51.5% | 33 |
| 0.6 | 91.4% | 53.1% | 32 |
| 0.7 | 74.3% | 53.8% | 26 |
| 0.8 | 45.7% | 56.2% | 16 |
| 0.9 | 14.3% | 60.0% | 5 |

#### full/tta/crop: own

No images in this group.

#### full/tta/crop: all

Images: 162 | accuracy 85.2% | macro recall 85.7% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 96.0% | 96.0% |
| W-yellow | 25 | 67.6% | 92.0% |
| W-brown | 25 | 87.5% | 56.0% |
| R-healthy | 25 | 95.8% | 92.0% |
| R-brownspot | 25 | 95.0% | 76.0% |
| R-blast | 25 | 75.0% | 96.0% |
| REJECT | 12 | 100.0% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 24 | 1 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 10 | 14 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 19 | 6 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 1 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 100.0% | 85.2% | 162 |
| 0.5 | 98.1% | 85.5% | 159 |
| 0.6 | 95.1% | 87.7% | 154 |
| 0.7 | 87.7% | 89.4% | 142 |
| 0.8 | 74.7% | 92.6% | 121 |
| 0.9 | 59.9% | 97.9% | 97 |

### full/tta/gate

#### full/tta/gate: internet

Images: 162 | accuracy 79.6% | macro recall 81.1% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.3% | 56.0% |
| W-yellow | 25 | 95.8% | 92.0% |
| W-brown | 25 | 87.5% | 56.0% |
| R-healthy | 25 | 95.8% | 92.0% |
| R-brownspot | 25 | 95.0% | 76.0% |
| R-blast | 25 | 77.4% | 96.0% |
| REJECT | 12 | 37.5% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 1 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 0 | 14 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 19 | 6 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 80.2% | 90.0% | 130 |
| 0.5 | 79.0% | 90.6% | 128 |
| 0.6 | 76.5% | 92.7% | 124 |
| 0.7 | 73.5% | 93.3% | 119 |
| 0.8 | 67.9% | 93.6% | 110 |
| 0.9 | 58.0% | 97.9% | 94 |

#### full/tta/gate: unseen

Images: 35 | accuracy 25.7% | macro recall 35.0% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | n/a | 0.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 100.0% | 100.0% |
| R-brownspot | 10 | 100.0% | 40.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 4 | 6 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 42.9% | 60.0% | 15 |
| 0.5 | 40.0% | 57.1% | 14 |
| 0.6 | 40.0% | 57.1% | 14 |
| 0.7 | 40.0% | 57.1% | 14 |
| 0.8 | 34.3% | 58.3% | 12 |
| 0.9 | 14.3% | 60.0% | 5 |

#### full/tta/gate: own

No images in this group.

#### full/tta/gate: all

Images: 162 | accuracy 79.6% | macro recall 81.1% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.3% | 56.0% |
| W-yellow | 25 | 95.8% | 92.0% |
| W-brown | 25 | 87.5% | 56.0% |
| R-healthy | 25 | 95.8% | 92.0% |
| R-brownspot | 25 | 95.0% | 76.0% |
| R-blast | 25 | 77.4% | 96.0% |
| REJECT | 12 | 37.5% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 1 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 0 | 14 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 19 | 6 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 80.2% | 90.0% | 130 |
| 0.5 | 79.0% | 90.6% | 128 |
| 0.6 | 76.5% | 92.7% | 124 |
| 0.7 | 73.5% | 93.3% | 119 |
| 0.8 | 67.9% | 93.6% | 110 |
| 0.9 | 58.0% | 97.9% | 94 |

### center/no-tta/plain

#### center/no-tta/plain: internet

Images: 162 | accuracy 74.7% | macro recall 76.0% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.3% | 56.0% |
| W-yellow | 25 | 91.7% | 88.0% |
| W-brown | 25 | 76.5% | 52.0% |
| R-healthy | 25 | 67.6% | 92.0% |
| R-brownspot | 25 | 88.2% | 60.0% |
| R-blast | 25 | 60.5% | 92.0% |
| REJECT | 12 | 64.7% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 1 | 0 | 8 | 1 | 0 | 1 |
| W-yellow | 0 | 22 | 3 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 1 | 13 | 0 | 0 | 5 | 5 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 1 | 15 | 9 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 93.2% | 80.1% | 151 |
| 0.5 | 87.0% | 84.4% | 141 |
| 0.6 | 80.2% | 89.2% | 130 |
| 0.7 | 72.2% | 93.2% | 117 |
| 0.8 | 63.0% | 96.1% | 102 |
| 0.9 | 40.1% | 96.9% | 65 |

#### center/no-tta/plain: unseen

Images: 35 | accuracy 20.0% | macro recall 30.0% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | n/a | 0.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 38.5% | 100.0% |
| R-brownspot | 10 | 66.7% | 20.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 0 | 0 | 0 | 8 | 1 | 0 | 1 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 0 | 5 | 5 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 2 | 8 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 74.3% | 26.9% | 26 |
| 0.5 | 57.1% | 35.0% | 20 |
| 0.6 | 51.4% | 38.9% | 18 |
| 0.7 | 37.1% | 53.8% | 13 |
| 0.8 | 25.7% | 66.7% | 9 |
| 0.9 | 11.4% | 50.0% | 4 |

#### center/no-tta/plain: own

No images in this group.

#### center/no-tta/plain: all

Images: 162 | accuracy 74.7% | macro recall 76.0% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.3% | 56.0% |
| W-yellow | 25 | 91.7% | 88.0% |
| W-brown | 25 | 76.5% | 52.0% |
| R-healthy | 25 | 67.6% | 92.0% |
| R-brownspot | 25 | 88.2% | 60.0% |
| R-blast | 25 | 60.5% | 92.0% |
| REJECT | 12 | 64.7% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 1 | 0 | 8 | 1 | 0 | 1 |
| W-yellow | 0 | 22 | 3 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 1 | 13 | 0 | 0 | 5 | 5 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 1 | 15 | 9 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 93.2% | 80.1% | 151 |
| 0.5 | 87.0% | 84.4% | 141 |
| 0.6 | 80.2% | 89.2% | 130 |
| 0.7 | 72.2% | 93.2% | 117 |
| 0.8 | 63.0% | 96.1% | 102 |
| 0.9 | 40.1% | 96.9% | 65 |

### center/no-tta/crop

#### center/no-tta/crop: internet

Images: 162 | accuracy 80.2% | macro recall 81.1% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 88.5% | 92.0% |
| W-yellow | 25 | 66.7% | 88.0% |
| W-brown | 25 | 81.2% | 52.0% |
| R-healthy | 25 | 88.5% | 92.0% |
| R-brownspot | 25 | 93.8% | 60.0% |
| R-blast | 25 | 67.6% | 92.0% |
| REJECT | 12 | 100.0% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 23 | 2 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 22 | 3 | 0 | 0 | 0 | 0 |
| W-brown | 3 | 9 | 13 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 1 | 15 | 9 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 1 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 98.8% | 81.2% | 160 |
| 0.5 | 96.3% | 82.7% | 156 |
| 0.6 | 89.5% | 88.3% | 145 |
| 0.7 | 84.0% | 91.2% | 136 |
| 0.8 | 74.7% | 92.6% | 121 |
| 0.9 | 59.9% | 96.9% | 97 |

#### center/no-tta/crop: unseen

Images: 35 | accuracy 45.7% | macro recall 52.5% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | 81.8% | 90.0% |
| W-yellow | 0 | 0.0% | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 100.0% | 100.0% |
| R-brownspot | 10 | 100.0% | 20.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | n/a | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 9 | 1 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 2 | 8 | 0 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 2 | 8 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 97.1% | 47.1% | 34 |
| 0.5 | 88.6% | 48.4% | 31 |
| 0.6 | 77.1% | 55.6% | 27 |
| 0.7 | 65.7% | 56.5% | 23 |
| 0.8 | 54.3% | 63.2% | 19 |
| 0.9 | 20.0% | 71.4% | 7 |

#### center/no-tta/crop: own

No images in this group.

#### center/no-tta/crop: all

Images: 162 | accuracy 80.2% | macro recall 81.1% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 88.5% | 92.0% |
| W-yellow | 25 | 66.7% | 88.0% |
| W-brown | 25 | 81.2% | 52.0% |
| R-healthy | 25 | 88.5% | 92.0% |
| R-brownspot | 25 | 93.8% | 60.0% |
| R-blast | 25 | 67.6% | 92.0% |
| REJECT | 12 | 100.0% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 23 | 2 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 22 | 3 | 0 | 0 | 0 | 0 |
| W-brown | 3 | 9 | 13 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 1 | 15 | 9 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 1 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 98.8% | 81.2% | 160 |
| 0.5 | 96.3% | 82.7% | 156 |
| 0.6 | 89.5% | 88.3% | 145 |
| 0.7 | 84.0% | 91.2% | 136 |
| 0.8 | 74.7% | 92.6% | 121 |
| 0.9 | 59.9% | 96.9% | 97 |

### center/no-tta/gate

#### center/no-tta/gate: internet

Images: 162 | accuracy 75.3% | macro recall 77.1% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.3% | 56.0% |
| W-yellow | 25 | 91.7% | 88.0% |
| W-brown | 25 | 81.2% | 52.0% |
| R-healthy | 25 | 88.5% | 92.0% |
| R-brownspot | 25 | 93.8% | 60.0% |
| R-blast | 25 | 69.7% | 92.0% |
| REJECT | 12 | 37.5% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 1 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 22 | 3 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 1 | 13 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 1 | 15 | 9 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 79.6% | 85.3% | 129 |
| 0.5 | 79.0% | 85.9% | 128 |
| 0.6 | 73.5% | 91.6% | 119 |
| 0.7 | 70.4% | 93.9% | 114 |
| 0.8 | 64.2% | 95.2% | 104 |
| 0.9 | 55.6% | 96.7% | 90 |

#### center/no-tta/gate: unseen

Images: 35 | accuracy 20.0% | macro recall 30.0% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | n/a | 0.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 100.0% | 100.0% |
| R-brownspot | 10 | 100.0% | 20.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 2 | 8 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 42.9% | 46.7% | 15 |
| 0.5 | 42.9% | 46.7% | 15 |
| 0.6 | 37.1% | 53.8% | 13 |
| 0.7 | 34.3% | 58.3% | 12 |
| 0.8 | 28.6% | 70.0% | 10 |
| 0.9 | 20.0% | 71.4% | 7 |

#### center/no-tta/gate: own

No images in this group.

#### center/no-tta/gate: all

Images: 162 | accuracy 75.3% | macro recall 77.1% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.3% | 56.0% |
| W-yellow | 25 | 91.7% | 88.0% |
| W-brown | 25 | 81.2% | 52.0% |
| R-healthy | 25 | 88.5% | 92.0% |
| R-brownspot | 25 | 93.8% | 60.0% |
| R-blast | 25 | 69.7% | 92.0% |
| REJECT | 12 | 37.5% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 1 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 22 | 3 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 1 | 13 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 1 | 15 | 9 | 0 |
| R-blast | 0 | 0 | 0 | 2 | 0 | 23 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 79.6% | 85.3% | 129 |
| 0.5 | 79.0% | 85.9% | 128 |
| 0.6 | 73.5% | 91.6% | 119 |
| 0.7 | 70.4% | 93.9% | 114 |
| 0.8 | 64.2% | 95.2% | 104 |
| 0.9 | 55.6% | 96.7% | 90 |

### center/tta/plain

#### center/tta/plain: internet

Images: 162 | accuracy 75.9% | macro recall 77.1% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.3% | 56.0% |
| W-yellow | 25 | 91.7% | 88.0% |
| W-brown | 25 | 76.5% | 52.0% |
| R-healthy | 25 | 69.7% | 92.0% |
| R-brownspot | 25 | 88.9% | 64.0% |
| R-blast | 25 | 60.0% | 96.0% |
| REJECT | 12 | 73.3% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 1 | 0 | 8 | 1 | 0 | 1 |
| W-yellow | 0 | 22 | 3 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 1 | 13 | 0 | 0 | 7 | 3 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 1 | 16 | 8 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 95.1% | 79.9% | 154 |
| 0.5 | 89.5% | 84.8% | 145 |
| 0.6 | 80.2% | 89.2% | 130 |
| 0.7 | 72.2% | 93.2% | 117 |
| 0.8 | 63.6% | 96.1% | 103 |
| 0.9 | 37.7% | 96.7% | 61 |

#### center/tta/plain: unseen

Images: 35 | accuracy 20.0% | macro recall 30.0% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | n/a | 0.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 38.5% | 100.0% |
| R-brownspot | 10 | 66.7% | 20.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 0 | 0 | 0 | 8 | 1 | 0 | 1 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 0 | 7 | 3 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 2 | 8 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 80.0% | 25.0% | 28 |
| 0.5 | 62.9% | 31.8% | 22 |
| 0.6 | 48.6% | 41.2% | 17 |
| 0.7 | 37.1% | 53.8% | 13 |
| 0.8 | 28.6% | 70.0% | 10 |
| 0.9 | 8.6% | 33.3% | 3 |

#### center/tta/plain: own

No images in this group.

#### center/tta/plain: all

Images: 162 | accuracy 75.9% | macro recall 77.1% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.3% | 56.0% |
| W-yellow | 25 | 91.7% | 88.0% |
| W-brown | 25 | 76.5% | 52.0% |
| R-healthy | 25 | 69.7% | 92.0% |
| R-brownspot | 25 | 88.9% | 64.0% |
| R-blast | 25 | 60.0% | 96.0% |
| REJECT | 12 | 73.3% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 1 | 0 | 8 | 1 | 0 | 1 |
| W-yellow | 0 | 22 | 3 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 1 | 13 | 0 | 0 | 7 | 3 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 1 | 16 | 8 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 95.1% | 79.9% | 154 |
| 0.5 | 89.5% | 84.8% | 145 |
| 0.6 | 80.2% | 89.2% | 130 |
| 0.7 | 72.2% | 93.2% | 117 |
| 0.8 | 63.6% | 96.1% | 103 |
| 0.9 | 37.7% | 96.7% | 61 |

### center/tta/crop

#### center/tta/crop: internet

Images: 162 | accuracy 81.5% | macro recall 82.2% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 95.8% | 92.0% |
| W-yellow | 25 | 62.9% | 88.0% |
| W-brown | 25 | 81.2% | 52.0% |
| R-healthy | 25 | 92.0% | 92.0% |
| R-brownspot | 25 | 94.1% | 64.0% |
| R-blast | 25 | 70.6% | 96.0% |
| REJECT | 12 | 100.0% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 23 | 2 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 22 | 3 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 11 | 13 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 1 | 16 | 8 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 1 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 100.0% | 81.5% | 162 |
| 0.5 | 94.4% | 85.6% | 153 |
| 0.6 | 90.1% | 87.7% | 146 |
| 0.7 | 82.7% | 90.3% | 134 |
| 0.8 | 77.8% | 92.1% | 126 |
| 0.9 | 59.3% | 96.9% | 96 |

#### center/tta/crop: unseen

Images: 35 | accuracy 45.7% | macro recall 52.5% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | 100.0% | 90.0% |
| W-yellow | 0 | 0.0% | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 100.0% | 100.0% |
| R-brownspot | 10 | 100.0% | 20.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | n/a | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 9 | 1 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 10 | 0 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 2 | 8 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 100.0% | 45.7% | 35 |
| 0.5 | 82.9% | 51.7% | 29 |
| 0.6 | 74.3% | 53.8% | 26 |
| 0.7 | 68.6% | 54.2% | 24 |
| 0.8 | 57.1% | 60.0% | 20 |
| 0.9 | 25.7% | 77.8% | 9 |

#### center/tta/crop: own

No images in this group.

#### center/tta/crop: all

Images: 162 | accuracy 81.5% | macro recall 82.2% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 95.8% | 92.0% |
| W-yellow | 25 | 62.9% | 88.0% |
| W-brown | 25 | 81.2% | 52.0% |
| R-healthy | 25 | 92.0% | 92.0% |
| R-brownspot | 25 | 94.1% | 64.0% |
| R-blast | 25 | 70.6% | 96.0% |
| REJECT | 12 | 100.0% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 23 | 2 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 22 | 3 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 11 | 13 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 1 | 16 | 8 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 1 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 100.0% | 81.5% | 162 |
| 0.5 | 94.4% | 85.6% | 153 |
| 0.6 | 90.1% | 87.7% | 146 |
| 0.7 | 82.7% | 90.3% | 134 |
| 0.8 | 77.8% | 92.1% | 126 |
| 0.9 | 59.3% | 96.9% | 96 |

### center/tta/gate

#### center/tta/gate: internet

Images: 162 | accuracy 76.5% | macro recall 78.3% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.3% | 56.0% |
| W-yellow | 25 | 91.7% | 88.0% |
| W-brown | 25 | 81.2% | 52.0% |
| R-healthy | 25 | 92.0% | 92.0% |
| R-brownspot | 25 | 94.1% | 64.0% |
| R-blast | 25 | 72.7% | 96.0% |
| REJECT | 12 | 37.5% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 1 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 22 | 3 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 1 | 13 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 1 | 16 | 8 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 80.2% | 86.2% | 130 |
| 0.5 | 77.8% | 88.9% | 126 |
| 0.6 | 74.7% | 90.9% | 121 |
| 0.7 | 68.5% | 93.7% | 111 |
| 0.8 | 66.7% | 94.4% | 108 |
| 0.9 | 56.8% | 96.7% | 92 |

#### center/tta/gate: unseen

Images: 35 | accuracy 20.0% | macro recall 30.0% | crop confusion (model's top label on the wrong crop) 57.1%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | n/a | 0.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | 100.0% | 100.0% |
| R-brownspot | 10 | 100.0% | 20.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 5 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 2 | 8 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 42.9% | 46.7% | 15 |
| 0.5 | 40.0% | 50.0% | 14 |
| 0.6 | 37.1% | 53.8% | 13 |
| 0.7 | 34.3% | 58.3% | 12 |
| 0.8 | 31.4% | 63.6% | 11 |
| 0.9 | 25.7% | 77.8% | 9 |

#### center/tta/gate: own

No images in this group.

#### center/tta/gate: all

Images: 162 | accuracy 76.5% | macro recall 78.3% | crop confusion (model's top label on the wrong crop) 13.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.3% | 56.0% |
| W-yellow | 25 | 91.7% | 88.0% |
| W-brown | 25 | 81.2% | 52.0% |
| R-healthy | 25 | 92.0% | 92.0% |
| R-brownspot | 25 | 94.1% | 64.0% |
| R-blast | 25 | 72.7% | 96.0% |
| REJECT | 12 | 37.5% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 14 | 1 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 22 | 3 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 1 | 13 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 23 | 1 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 1 | 16 | 8 | 0 |
| R-blast | 0 | 0 | 0 | 1 | 0 | 24 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 80.2% | 86.2% | 130 |
| 0.5 | 77.8% | 88.9% | 126 |
| 0.6 | 74.7% | 90.9% | 121 |
| 0.7 | 68.5% | 93.7% | 111 |
| 0.8 | 66.7% | 94.4% | 108 |
| 0.9 | 56.8% | 96.7% | 92 |

## Mistakes (first variant, for manual review)

| path | truth | predicted | confidence | model top label |
|---|---|---|---|---|
| images/internet/wheat_yellow_rust/jic_YellowRust1600.png | W-yellow | W-brown | 0.86 | Wheat___Brown_Rust |
| images/internet/wheat_yellow_rust/jic_YellowRust1579.png | W-yellow | W-brown | 0.62 | Wheat___Brown_Rust |
| images/internet/wheat_healthy/jic_Healthy264.png | W-healthy | W-yellow | 0.44 | Wheat___Yellow_Rust |
| images/internet/wheat_brown_rust/iari_35.jpg | W-brown | R-brownspot | 0.25 | Rice___Brown_Spot |
| images/internet/wheat_brown_rust/iari_26.jpg | W-brown | R-blast | 0.67 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_28.jpg | W-brown | R-blast | 0.58 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_44.jpg | W-brown | R-blast | 0.53 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_19.jpg | W-brown | R-blast | 0.78 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_6.jpg | W-brown | R-blast | 0.57 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_17.jpg | W-brown | R-blast | 0.53 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_36.jpg | W-brown | R-blast | 0.93 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_46.jpg | W-brown | R-blast | 0.87 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_3.jpg | W-brown | REJECT | 0.45 | Corn___Common_Rust |
| images/internet/wheat_healthy/iari_19.jpg | W-healthy | R-healthy | 0.30 | Rice___Healthy |
| images/internet/wheat_healthy/iari_67.jpg | W-healthy | R-healthy | 0.30 | Rice___Healthy |
| images/internet/wheat_healthy/iari_40.jpg | W-healthy | R-healthy | 0.76 | Rice___Healthy |
| images/internet/wheat_healthy/iari_42.jpg | W-healthy | R-blast | 0.24 | Rice___Leaf_Blast |
| images/internet/wheat_healthy/iari_45.jpg | W-healthy | R-healthy | 0.81 | Rice___Healthy |
| images/internet/wheat_healthy/iari_68.jpg | W-healthy | R-healthy | 0.65 | Rice___Healthy |
| images/internet/wheat_healthy/iari_25.jpg | W-healthy | R-healthy | 0.65 | Rice___Healthy |
| images/internet/wheat_healthy/iari_31.jpg | W-healthy | R-healthy | 0.39 | Rice___Healthy |
| images/internet/wheat_healthy/iari_34.jpg | W-healthy | R-healthy | 0.33 | Rice___Healthy |
| images/internet/wheat_healthy/iari_14.jpg | W-healthy | R-healthy | 0.68 | Rice___Healthy |
| images/internet/rice_brown_spot/rl06b_brown_spot_(121).jpg | R-brownspot | R-blast | 0.38 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(63).jpg | R-brownspot | R-blast | 0.68 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(180).jpg | R-brownspot | R-blast | 0.94 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(152).jpg | R-brownspot | R-blast | 0.49 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(70).jpg | R-brownspot | R-blast | 0.95 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(197).jpg | R-brownspot | R-blast | 0.79 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(310).jpg | R-brownspot | R-blast | 0.86 | Rice___Leaf_Blast |
| images/internet/rice_healthy/bd5_IMG_20241031_133852.jpg | R-healthy | R-brownspot | 0.56 | Rice___Brown_Spot |
| images/internet/rice_healthy/bd5_IMG_20241031_132640.jpg | R-healthy | R-blast | 0.54 | Rice___Leaf_Blast |
| images/internet/rice_leaf_blast/bd5_IMG20241103121121.jpg | R-blast | R-healthy | 0.53 | Rice___Healthy |
| images/internet/rice_leaf_blast/bd5_IMG_20241103_122532.jpg | R-blast | R-healthy | 0.59 | Rice___Healthy |
| images/internet/negative/soilclass_IMG20231122151409.jpg | REJECT | W-brown | 0.53 | Wheat___Brown_Rust |
