# Disease model evaluation

Model: `crop_leaf_diseases_vit` | images: 162 | run time 29 s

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
| full/no-tta/plain | internet | 162 | 59.3% | 61.0% | 22.7% | 65.6% | 80.9% |
| full/no-tta/plain | unseen | 35 | 5.7% | 5.0% | 65.7% | 0.0% | 60.0% |
| full/no-tta/plain | all | 162 | 59.3% | 61.0% | 22.7% | 65.6% | 80.9% |
| full/no-tta/crop | internet | 162 | 61.7% | 59.0% | 22.7% | 69.4% | 82.7% |
| full/no-tta/crop | unseen | 35 | 28.6% | 25.0% | 65.7% | 32.0% | 71.4% |
| full/no-tta/crop | all | 162 | 61.7% | 59.0% | 22.7% | 69.4% | 82.7% |
| full/no-tta/gate | internet | 162 | 60.5% | 63.4% | 22.7% | 77.3% | 67.9% |
| full/no-tta/gate | unseen | 35 | 5.7% | 5.0% | 65.7% | 18.2% | 31.4% |
| full/no-tta/gate | all | 162 | 60.5% | 63.4% | 22.7% | 77.3% | 67.9% |
| full/tta/plain | internet | 162 | 59.3% | 61.7% | 23.3% | 67.7% | 80.2% |
| full/tta/plain | unseen | 35 | 2.9% | 2.5% | 68.6% | 0.0% | 62.9% |
| full/tta/plain | all | 162 | 59.3% | 61.7% | 23.3% | 67.7% | 80.2% |
| full/tta/crop | internet | 162 | 61.1% | 58.4% | 23.3% | 70.3% | 79.0% |
| full/tta/crop | unseen | 35 | 22.9% | 20.0% | 68.6% | 28.0% | 71.4% |
| full/tta/crop | all | 162 | 61.1% | 58.4% | 23.3% | 70.3% | 79.0% |
| full/tta/gate | internet | 162 | 59.9% | 62.9% | 23.3% | 78.1% | 64.8% |
| full/tta/gate | unseen | 35 | 2.9% | 2.5% | 68.6% | 10.0% | 28.6% |
| full/tta/gate | all | 162 | 59.9% | 62.9% | 23.3% | 78.1% | 64.8% |
| center/no-tta/plain | internet | 162 | 58.6% | 61.1% | 24.7% | 64.2% | 82.7% |
| center/no-tta/plain | unseen | 35 | 2.9% | 2.5% | 71.4% | 3.8% | 74.3% |
| center/no-tta/plain | all | 162 | 58.6% | 61.1% | 24.7% | 64.2% | 82.7% |
| center/no-tta/crop | internet | 162 | 64.2% | 61.3% | 24.7% | 68.7% | 80.9% |
| center/no-tta/crop | unseen | 35 | 31.4% | 27.5% | 71.4% | 29.6% | 77.1% |
| center/no-tta/crop | all | 162 | 64.2% | 61.3% | 24.7% | 68.7% | 80.9% |
| center/no-tta/gate | internet | 162 | 59.3% | 62.3% | 24.7% | 76.4% | 65.4% |
| center/no-tta/gate | unseen | 35 | 2.9% | 2.5% | 71.4% | 10.0% | 28.6% |
| center/no-tta/gate | all | 162 | 59.3% | 62.3% | 24.7% | 76.4% | 65.4% |
| center/tta/plain | internet | 162 | 58.0% | 60.5% | 24.7% | 66.2% | 80.2% |
| center/tta/plain | unseen | 35 | 2.9% | 2.5% | 71.4% | 0.0% | 71.4% |
| center/tta/plain | all | 162 | 58.0% | 60.5% | 24.7% | 66.2% | 80.2% |
| center/tta/crop | internet | 162 | 63.0% | 59.5% | 24.7% | 70.4% | 77.2% |
| center/tta/crop | unseen | 35 | 31.4% | 27.5% | 71.4% | 30.8% | 74.3% |
| center/tta/crop | all | 162 | 63.0% | 59.5% | 24.7% | 70.4% | 77.2% |
| center/tta/gate | internet | 162 | 58.6% | 61.7% | 24.7% | 77.5% | 63.0% |
| center/tta/gate | unseen | 35 | 2.9% | 2.5% | 71.4% | 0.0% | 25.7% |
| center/tta/gate | all | 162 | 58.6% | 61.7% | 24.7% | 77.5% | 63.0% |

## Accuracy per source dataset (correct / images)

| class | source | full/no-tta/plain | full/no-tta/crop | full/no-tta/gate | full/tta/plain | full/tta/crop | full/tta/gate | center/no-tta/plain | center/no-tta/crop | center/no-tta/gate | center/tta/plain | center/tta/crop | center/tta/gate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| REJECT | cosev | 6/6 | 0/6 | 6/6 | 6/6 | 0/6 | 6/6 | 6/6 | 0/6 | 6/6 | 6/6 | 0/6 | 6/6 |
| REJECT | soilclass | 1/2 | 1/2 | 2/2 | 1/2 | 1/2 | 2/2 | 1/2 | 1/2 | 2/2 | 1/2 | 1/2 | 2/2 |
| REJECT | soilmoist | 3/4 | 2/4 | 4/4 | 4/4 | 2/4 | 4/4 | 4/4 | 2/4 | 4/4 | 4/4 | 1/4 | 4/4 |
| R-brownspot | riceleafbd | 8/15 | 8/15 | 8/15 | 9/15 | 9/15 | 9/15 | 8/15 | 9/15 | 8/15 | 9/15 | 10/15 | 9/15 |
| R-brownspot | rl06b | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 1/10 | 1/10 | 1/10 | 1/10 | 1/10 | 1/10 |
| R-healthy | bd5 | 5/10 | 6/10 | 5/10 | 5/10 | 6/10 | 5/10 | 5/10 | 6/10 | 5/10 | 5/10 | 6/10 | 5/10 |
| R-healthy | riceleafbd | 0/10 | 2/10 | 0/10 | 0/10 | 3/10 | 0/10 | 0/10 | 5/10 | 0/10 | 0/10 | 5/10 | 0/10 |
| R-healthy | rl06h | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 | 0/5 |
| R-blast | bd5 | 17/25 | 17/25 | 17/25 | 16/25 | 16/25 | 16/25 | 17/25 | 17/25 | 17/25 | 16/25 | 16/25 | 16/25 |
| W-brown | iari | 0/10 | 1/10 | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 2/10 | 0/10 | 0/10 | 2/10 | 0/10 |
| W-brown | jic | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 |
| W-healthy | iari | 2/10 | 9/10 | 2/10 | 1/10 | 8/10 | 1/10 | 0/10 | 8/10 | 0/10 | 0/10 | 8/10 | 0/10 |
| W-healthy | jic | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 | 15/15 |
| W-yellow | jic | 24/25 | 24/25 | 24/25 | 24/25 | 24/25 | 24/25 | 23/25 | 23/25 | 23/25 | 22/25 | 22/25 | 22/25 |

## Details per variant

### full/no-tta/plain

#### full/no-tta/plain: internet

Images: 162 | accuracy 59.3% | macro recall 61.0% | crop confusion (model's top label on the wrong crop) 22.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 53.1% | 68.0% |
| W-yellow | 25 | 100.0% | 96.0% |
| W-brown | 25 | 88.2% | 60.0% |
| R-healthy | 25 | 55.6% | 20.0% |
| R-brownspot | 25 | 47.1% | 32.0% |
| R-blast | 25 | 41.5% | 68.0% |
| REJECT | 12 | 45.5% | 83.3% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 17 | 0 | 0 | 0 | 0 | 1 | 7 |
| W-yellow | 0 | 24 | 1 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 6 | 4 |
| R-healthy | 15 | 0 | 0 | 5 | 4 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 8 | 16 | 1 |
| R-blast | 0 | 0 | 0 | 4 | 4 | 17 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 1 | 0 | 10 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 94.4% | 62.1% | 153 |
| 0.5 | 88.9% | 62.5% | 144 |
| 0.6 | 80.9% | 65.6% | 131 |
| 0.7 | 75.3% | 67.2% | 122 |
| 0.8 | 66.7% | 72.2% | 108 |
| 0.9 | 56.8% | 73.9% | 92 |

#### full/no-tta/plain: unseen

Images: 35 | accuracy 5.7% | macro recall 5.0% | crop confusion (model's top label on the wrong crop) 65.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | 33.3% | 20.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | n/a | 0.0% |
| R-brownspot | 10 | n/a | 0.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 2 | 0 | 0 | 0 | 0 | 1 | 7 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 0 | 6 | 4 |
| R-healthy | 4 | 0 | 0 | 0 | 0 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 0 | 9 | 1 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 85.7% | 3.3% | 30 |
| 0.5 | 74.3% | 0.0% | 26 |
| 0.6 | 60.0% | 0.0% | 21 |
| 0.7 | 51.4% | 0.0% | 18 |
| 0.8 | 37.1% | 0.0% | 13 |
| 0.9 | 31.4% | 0.0% | 11 |

#### full/no-tta/plain: own

No images in this group.

#### full/no-tta/plain: all

Images: 162 | accuracy 59.3% | macro recall 61.0% | crop confusion (model's top label on the wrong crop) 22.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 53.1% | 68.0% |
| W-yellow | 25 | 100.0% | 96.0% |
| W-brown | 25 | 88.2% | 60.0% |
| R-healthy | 25 | 55.6% | 20.0% |
| R-brownspot | 25 | 47.1% | 32.0% |
| R-blast | 25 | 41.5% | 68.0% |
| REJECT | 12 | 45.5% | 83.3% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 17 | 0 | 0 | 0 | 0 | 1 | 7 |
| W-yellow | 0 | 24 | 1 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 6 | 4 |
| R-healthy | 15 | 0 | 0 | 5 | 4 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 8 | 16 | 1 |
| R-blast | 0 | 0 | 0 | 4 | 4 | 17 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 1 | 0 | 10 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 94.4% | 62.1% | 153 |
| 0.5 | 88.9% | 62.5% | 144 |
| 0.6 | 80.9% | 65.6% | 131 |
| 0.7 | 75.3% | 67.2% | 122 |
| 0.8 | 66.7% | 72.2% | 108 |
| 0.9 | 56.8% | 73.9% | 92 |

### full/no-tta/crop

#### full/no-tta/crop: internet

Images: 162 | accuracy 61.7% | macro recall 59.0% | crop confusion (model's top label on the wrong crop) 22.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 92.3% | 96.0% |
| W-yellow | 25 | 64.9% | 96.0% |
| W-brown | 25 | 94.1% | 64.0% |
| R-healthy | 25 | 66.7% | 32.0% |
| R-brownspot | 25 | 34.8% | 32.0% |
| R-blast | 25 | 40.5% | 68.0% |
| REJECT | 12 | 60.0% | 25.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 24 | 0 | 0 | 0 | 0 | 0 | 1 |
| W-yellow | 0 | 24 | 1 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 8 | 16 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 8 | 9 | 8 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 8 | 16 | 1 |
| R-blast | 0 | 0 | 0 | 4 | 4 | 17 | 0 |
| REJECT | 1 | 5 | 0 | 0 | 2 | 1 | 3 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 98.8% | 61.9% | 160 |
| 0.5 | 89.5% | 65.5% | 145 |
| 0.6 | 82.7% | 69.4% | 134 |
| 0.7 | 73.5% | 72.3% | 119 |
| 0.8 | 64.8% | 78.1% | 105 |
| 0.9 | 57.4% | 81.7% | 93 |

#### full/no-tta/crop: unseen

Images: 35 | accuracy 28.6% | macro recall 25.0% | crop confusion (model's top label on the wrong crop) 65.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | 90.0% | 90.0% |
| W-yellow | 0 | 0.0% | n/a |
| W-brown | 10 | 100.0% | 10.0% |
| R-healthy | 5 | n/a | 0.0% |
| R-brownspot | 10 | n/a | 0.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 9 | 0 | 0 | 0 | 0 | 0 | 1 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 8 | 1 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 0 | 9 | 1 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 94.3% | 27.3% | 33 |
| 0.5 | 80.0% | 32.1% | 28 |
| 0.6 | 71.4% | 32.0% | 25 |
| 0.7 | 57.1% | 30.0% | 20 |
| 0.8 | 45.7% | 31.2% | 16 |
| 0.9 | 37.1% | 23.1% | 13 |

#### full/no-tta/crop: own

No images in this group.

#### full/no-tta/crop: all

Images: 162 | accuracy 61.7% | macro recall 59.0% | crop confusion (model's top label on the wrong crop) 22.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 92.3% | 96.0% |
| W-yellow | 25 | 64.9% | 96.0% |
| W-brown | 25 | 94.1% | 64.0% |
| R-healthy | 25 | 66.7% | 32.0% |
| R-brownspot | 25 | 34.8% | 32.0% |
| R-blast | 25 | 40.5% | 68.0% |
| REJECT | 12 | 60.0% | 25.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 24 | 0 | 0 | 0 | 0 | 0 | 1 |
| W-yellow | 0 | 24 | 1 | 0 | 0 | 0 | 0 |
| W-brown | 1 | 8 | 16 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 8 | 9 | 8 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 8 | 16 | 1 |
| R-blast | 0 | 0 | 0 | 4 | 4 | 17 | 0 |
| REJECT | 1 | 5 | 0 | 0 | 2 | 1 | 3 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 98.8% | 61.9% | 160 |
| 0.5 | 89.5% | 65.5% | 145 |
| 0.6 | 82.7% | 69.4% | 134 |
| 0.7 | 73.5% | 72.3% | 119 |
| 0.8 | 64.8% | 78.1% | 105 |
| 0.9 | 57.4% | 81.7% | 93 |

### full/no-tta/gate

#### full/no-tta/gate: internet

Images: 162 | accuracy 60.5% | macro recall 63.4% | crop confusion (model's top label on the wrong crop) 22.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 100.0% | 68.0% |
| W-yellow | 25 | 100.0% | 96.0% |
| W-brown | 25 | 93.8% | 60.0% |
| R-healthy | 25 | 55.6% | 20.0% |
| R-brownspot | 25 | 50.0% | 32.0% |
| R-blast | 25 | 50.0% | 68.0% |
| REJECT | 12 | 26.1% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 17 | 0 | 0 | 0 | 0 | 0 | 8 |
| W-yellow | 0 | 24 | 1 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 5 | 4 | 1 | 15 |
| R-brownspot | 0 | 0 | 0 | 0 | 8 | 16 | 1 |
| R-blast | 0 | 0 | 0 | 4 | 4 | 17 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 71.6% | 74.1% | 116 |
| 0.5 | 71.0% | 74.8% | 115 |
| 0.6 | 67.9% | 77.3% | 110 |
| 0.7 | 63.0% | 79.4% | 102 |
| 0.8 | 59.9% | 81.4% | 97 |
| 0.9 | 53.7% | 85.1% | 87 |

#### full/no-tta/gate: unseen

Images: 35 | accuracy 5.7% | macro recall 5.0% | crop confusion (model's top label on the wrong crop) 65.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | 100.0% | 20.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | n/a | 0.0% |
| R-brownspot | 10 | n/a | 0.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 2 | 0 | 0 | 0 | 0 | 0 | 8 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 0 | 0 | 1 | 4 |
| R-brownspot | 0 | 0 | 0 | 0 | 0 | 9 | 1 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 34.3% | 16.7% | 12 |
| 0.5 | 34.3% | 16.7% | 12 |
| 0.6 | 31.4% | 18.2% | 11 |
| 0.7 | 28.6% | 20.0% | 10 |
| 0.8 | 25.7% | 22.2% | 9 |
| 0.9 | 20.0% | 14.3% | 7 |

#### full/no-tta/gate: own

No images in this group.

#### full/no-tta/gate: all

Images: 162 | accuracy 60.5% | macro recall 63.4% | crop confusion (model's top label on the wrong crop) 22.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 100.0% | 68.0% |
| W-yellow | 25 | 100.0% | 96.0% |
| W-brown | 25 | 93.8% | 60.0% |
| R-healthy | 25 | 55.6% | 20.0% |
| R-brownspot | 25 | 50.0% | 32.0% |
| R-blast | 25 | 50.0% | 68.0% |
| REJECT | 12 | 26.1% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 17 | 0 | 0 | 0 | 0 | 0 | 8 |
| W-yellow | 0 | 24 | 1 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 5 | 4 | 1 | 15 |
| R-brownspot | 0 | 0 | 0 | 0 | 8 | 16 | 1 |
| R-blast | 0 | 0 | 0 | 4 | 4 | 17 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 71.6% | 74.1% | 116 |
| 0.5 | 71.0% | 74.8% | 115 |
| 0.6 | 67.9% | 77.3% | 110 |
| 0.7 | 63.0% | 79.4% | 102 |
| 0.8 | 59.9% | 81.4% | 97 |
| 0.9 | 53.7% | 85.1% | 87 |

### full/tta/plain

#### full/tta/plain: internet

Images: 162 | accuracy 59.3% | macro recall 61.7% | crop confusion (model's top label on the wrong crop) 23.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 50.0% | 64.0% |
| W-yellow | 25 | 100.0% | 96.0% |
| W-brown | 25 | 88.2% | 60.0% |
| R-healthy | 25 | 55.6% | 20.0% |
| R-brownspot | 25 | 52.9% | 36.0% |
| R-blast | 25 | 39.0% | 64.0% |
| REJECT | 12 | 50.0% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 16 | 0 | 0 | 0 | 0 | 2 | 7 |
| W-yellow | 0 | 24 | 1 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 6 | 4 |
| R-healthy | 16 | 0 | 0 | 5 | 3 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 9 | 16 | 0 |
| R-blast | 0 | 0 | 0 | 4 | 5 | 16 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 93.8% | 59.9% | 152 |
| 0.5 | 90.1% | 62.3% | 146 |
| 0.6 | 80.2% | 67.7% | 130 |
| 0.7 | 74.1% | 71.7% | 120 |
| 0.8 | 63.6% | 73.8% | 103 |
| 0.9 | 51.9% | 78.6% | 84 |

#### full/tta/plain: unseen

Images: 35 | accuracy 2.9% | macro recall 2.5% | crop confusion (model's top label on the wrong crop) 68.6%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | 16.7% | 10.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | n/a | 0.0% |
| R-brownspot | 10 | n/a | 0.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 1 | 0 | 0 | 0 | 0 | 2 | 7 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 0 | 6 | 4 |
| R-healthy | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 85.7% | 0.0% | 30 |
| 0.5 | 74.3% | 0.0% | 26 |
| 0.6 | 62.9% | 0.0% | 22 |
| 0.7 | 45.7% | 0.0% | 16 |
| 0.8 | 40.0% | 0.0% | 14 |
| 0.9 | 25.7% | 0.0% | 9 |

#### full/tta/plain: own

No images in this group.

#### full/tta/plain: all

Images: 162 | accuracy 59.3% | macro recall 61.7% | crop confusion (model's top label on the wrong crop) 23.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 50.0% | 64.0% |
| W-yellow | 25 | 100.0% | 96.0% |
| W-brown | 25 | 88.2% | 60.0% |
| R-healthy | 25 | 55.6% | 20.0% |
| R-brownspot | 25 | 52.9% | 36.0% |
| R-blast | 25 | 39.0% | 64.0% |
| REJECT | 12 | 50.0% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 16 | 0 | 0 | 0 | 0 | 2 | 7 |
| W-yellow | 0 | 24 | 1 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 6 | 4 |
| R-healthy | 16 | 0 | 0 | 5 | 3 | 1 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 9 | 16 | 0 |
| R-blast | 0 | 0 | 0 | 4 | 5 | 16 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 93.8% | 59.9% | 152 |
| 0.5 | 90.1% | 62.3% | 146 |
| 0.6 | 80.2% | 67.7% | 130 |
| 0.7 | 74.1% | 71.7% | 120 |
| 0.8 | 63.6% | 73.8% | 103 |
| 0.9 | 51.9% | 78.6% | 84 |

### full/tta/crop

#### full/tta/crop: internet

Images: 162 | accuracy 61.1% | macro recall 58.4% | crop confusion (model's top label on the wrong crop) 23.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 85.2% | 92.0% |
| W-yellow | 25 | 64.9% | 96.0% |
| W-brown | 25 | 93.8% | 60.0% |
| R-healthy | 25 | 69.2% | 36.0% |
| R-brownspot | 25 | 37.5% | 36.0% |
| R-blast | 25 | 39.0% | 64.0% |
| REJECT | 12 | 75.0% | 25.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 23 | 1 | 0 | 0 | 0 | 0 | 1 |
| W-yellow | 0 | 24 | 1 | 0 | 0 | 0 | 0 |
| W-brown | 2 | 8 | 15 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 9 | 8 | 8 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 9 | 16 | 0 |
| R-blast | 0 | 0 | 0 | 4 | 5 | 16 | 0 |
| REJECT | 2 | 4 | 0 | 0 | 2 | 1 | 3 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 96.9% | 60.5% | 157 |
| 0.5 | 91.4% | 63.5% | 148 |
| 0.6 | 79.0% | 70.3% | 128 |
| 0.7 | 73.5% | 73.9% | 119 |
| 0.8 | 63.0% | 81.4% | 102 |
| 0.9 | 53.1% | 82.6% | 86 |

#### full/tta/crop: unseen

Images: 35 | accuracy 22.9% | macro recall 20.0% | crop confusion (model's top label on the wrong crop) 68.6%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | 80.0% | 80.0% |
| W-yellow | 0 | 0.0% | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | n/a | 0.0% |
| R-brownspot | 10 | n/a | 0.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 8 | 1 | 0 | 0 | 0 | 0 | 1 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 2 | 8 | 0 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 97.1% | 23.5% | 34 |
| 0.5 | 91.4% | 25.0% | 32 |
| 0.6 | 71.4% | 28.0% | 25 |
| 0.7 | 60.0% | 28.6% | 21 |
| 0.8 | 45.7% | 31.2% | 16 |
| 0.9 | 37.1% | 15.4% | 13 |

#### full/tta/crop: own

No images in this group.

#### full/tta/crop: all

Images: 162 | accuracy 61.1% | macro recall 58.4% | crop confusion (model's top label on the wrong crop) 23.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 85.2% | 92.0% |
| W-yellow | 25 | 64.9% | 96.0% |
| W-brown | 25 | 93.8% | 60.0% |
| R-healthy | 25 | 69.2% | 36.0% |
| R-brownspot | 25 | 37.5% | 36.0% |
| R-blast | 25 | 39.0% | 64.0% |
| REJECT | 12 | 75.0% | 25.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 23 | 1 | 0 | 0 | 0 | 0 | 1 |
| W-yellow | 0 | 24 | 1 | 0 | 0 | 0 | 0 |
| W-brown | 2 | 8 | 15 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 9 | 8 | 8 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 9 | 16 | 0 |
| R-blast | 0 | 0 | 0 | 4 | 5 | 16 | 0 |
| REJECT | 2 | 4 | 0 | 0 | 2 | 1 | 3 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 96.9% | 60.5% | 157 |
| 0.5 | 91.4% | 63.5% | 148 |
| 0.6 | 79.0% | 70.3% | 128 |
| 0.7 | 73.5% | 73.9% | 119 |
| 0.8 | 63.0% | 81.4% | 102 |
| 0.9 | 53.1% | 82.6% | 86 |

### full/tta/gate

#### full/tta/gate: internet

Images: 162 | accuracy 59.9% | macro recall 62.9% | crop confusion (model's top label on the wrong crop) 23.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 100.0% | 64.0% |
| W-yellow | 25 | 100.0% | 96.0% |
| W-brown | 25 | 93.8% | 60.0% |
| R-healthy | 25 | 55.6% | 20.0% |
| R-brownspot | 25 | 52.9% | 36.0% |
| R-blast | 25 | 48.5% | 64.0% |
| REJECT | 12 | 25.5% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 16 | 0 | 0 | 0 | 0 | 0 | 9 |
| W-yellow | 0 | 24 | 1 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 5 | 3 | 1 | 16 |
| R-brownspot | 0 | 0 | 0 | 0 | 9 | 16 | 0 |
| R-blast | 0 | 0 | 0 | 4 | 5 | 16 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 71.0% | 73.9% | 115 |
| 0.5 | 70.4% | 74.6% | 114 |
| 0.6 | 64.8% | 78.1% | 105 |
| 0.7 | 62.3% | 81.2% | 101 |
| 0.8 | 56.2% | 86.8% | 91 |
| 0.9 | 49.4% | 87.5% | 80 |

#### full/tta/gate: unseen

Images: 35 | accuracy 2.9% | macro recall 2.5% | crop confusion (model's top label on the wrong crop) 68.6%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | 100.0% | 10.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | n/a | 0.0% |
| R-brownspot | 10 | n/a | 0.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 1 | 0 | 0 | 0 | 0 | 0 | 9 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 0 | 0 | 0 | 5 |
| R-brownspot | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 31.4% | 9.1% | 11 |
| 0.5 | 31.4% | 9.1% | 11 |
| 0.6 | 28.6% | 10.0% | 10 |
| 0.7 | 22.9% | 12.5% | 8 |
| 0.8 | 20.0% | 14.3% | 7 |
| 0.9 | 20.0% | 14.3% | 7 |

#### full/tta/gate: own

No images in this group.

#### full/tta/gate: all

Images: 162 | accuracy 59.9% | macro recall 62.9% | crop confusion (model's top label on the wrong crop) 23.3%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 100.0% | 64.0% |
| W-yellow | 25 | 100.0% | 96.0% |
| W-brown | 25 | 93.8% | 60.0% |
| R-healthy | 25 | 55.6% | 20.0% |
| R-brownspot | 25 | 52.9% | 36.0% |
| R-blast | 25 | 48.5% | 64.0% |
| REJECT | 12 | 25.5% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 16 | 0 | 0 | 0 | 0 | 0 | 9 |
| W-yellow | 0 | 24 | 1 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 5 | 3 | 1 | 16 |
| R-brownspot | 0 | 0 | 0 | 0 | 9 | 16 | 0 |
| R-blast | 0 | 0 | 0 | 4 | 5 | 16 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 71.0% | 73.9% | 115 |
| 0.5 | 70.4% | 74.6% | 114 |
| 0.6 | 64.8% | 78.1% | 105 |
| 0.7 | 62.3% | 81.2% | 101 |
| 0.8 | 56.2% | 86.8% | 91 |
| 0.9 | 49.4% | 87.5% | 80 |

### center/no-tta/plain

#### center/no-tta/plain: internet

Images: 162 | accuracy 58.6% | macro recall 61.1% | crop confusion (model's top label on the wrong crop) 24.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 50.0% | 60.0% |
| W-yellow | 25 | 95.8% | 92.0% |
| W-brown | 25 | 78.9% | 60.0% |
| R-healthy | 25 | 55.6% | 20.0% |
| R-brownspot | 25 | 52.9% | 36.0% |
| R-blast | 25 | 48.6% | 68.0% |
| REJECT | 12 | 39.3% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 15 | 0 | 0 | 0 | 0 | 1 | 9 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 2 | 8 |
| R-healthy | 15 | 1 | 0 | 5 | 4 | 0 | 0 |
| R-brownspot | 0 | 0 | 1 | 0 | 9 | 15 | 0 |
| R-blast | 0 | 0 | 0 | 4 | 4 | 17 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 95.7% | 60.6% | 155 |
| 0.5 | 88.9% | 62.5% | 144 |
| 0.6 | 82.7% | 64.2% | 134 |
| 0.7 | 78.4% | 63.0% | 127 |
| 0.8 | 66.7% | 65.7% | 108 |
| 0.9 | 49.4% | 67.5% | 80 |

#### center/no-tta/plain: unseen

Images: 35 | accuracy 2.9% | macro recall 2.5% | crop confusion (model's top label on the wrong crop) 71.4%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | 0.0% | 0.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | n/a | 0.0% |
| R-brownspot | 10 | 100.0% | 10.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 0 | 0 | 0 | 0 | 0 | 1 | 9 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 0 | 2 | 8 |
| R-healthy | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 1 | 9 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 94.3% | 3.0% | 33 |
| 0.5 | 85.7% | 3.3% | 30 |
| 0.6 | 74.3% | 3.8% | 26 |
| 0.7 | 71.4% | 4.0% | 25 |
| 0.8 | 51.4% | 0.0% | 18 |
| 0.9 | 37.1% | 0.0% | 13 |

#### center/no-tta/plain: own

No images in this group.

#### center/no-tta/plain: all

Images: 162 | accuracy 58.6% | macro recall 61.1% | crop confusion (model's top label on the wrong crop) 24.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 50.0% | 60.0% |
| W-yellow | 25 | 95.8% | 92.0% |
| W-brown | 25 | 78.9% | 60.0% |
| R-healthy | 25 | 55.6% | 20.0% |
| R-brownspot | 25 | 52.9% | 36.0% |
| R-blast | 25 | 48.6% | 68.0% |
| REJECT | 12 | 39.3% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 15 | 0 | 0 | 0 | 0 | 1 | 9 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 2 | 8 |
| R-healthy | 15 | 1 | 0 | 5 | 4 | 0 | 0 |
| R-brownspot | 0 | 0 | 1 | 0 | 9 | 15 | 0 |
| R-blast | 0 | 0 | 0 | 4 | 4 | 17 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 95.7% | 60.6% | 155 |
| 0.5 | 88.9% | 62.5% | 144 |
| 0.6 | 82.7% | 64.2% | 134 |
| 0.7 | 78.4% | 63.0% | 127 |
| 0.8 | 66.7% | 65.7% | 108 |
| 0.9 | 49.4% | 67.5% | 80 |

### center/no-tta/crop

#### center/no-tta/crop: internet

Images: 162 | accuracy 64.2% | macro recall 61.3% | crop confusion (model's top label on the wrong crop) 24.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 85.2% | 92.0% |
| W-yellow | 25 | 69.7% | 92.0% |
| W-brown | 25 | 81.0% | 68.0% |
| R-healthy | 25 | 73.3% | 44.0% |
| R-brownspot | 25 | 45.5% | 40.0% |
| R-blast | 25 | 41.5% | 68.0% |
| REJECT | 12 | 100.0% | 25.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 23 | 2 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 3 | 5 | 17 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 11 | 6 | 8 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 10 | 15 | 0 |
| R-blast | 0 | 0 | 0 | 4 | 4 | 17 | 0 |
| REJECT | 1 | 3 | 2 | 0 | 2 | 1 | 3 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 98.8% | 64.4% | 160 |
| 0.5 | 90.1% | 65.8% | 146 |
| 0.6 | 80.9% | 68.7% | 131 |
| 0.7 | 69.8% | 71.7% | 113 |
| 0.8 | 60.5% | 75.5% | 98 |
| 0.9 | 51.2% | 79.5% | 83 |

#### center/no-tta/crop: unseen

Images: 35 | accuracy 31.4% | macro recall 27.5% | crop confusion (model's top label on the wrong crop) 71.4%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | 72.7% | 80.0% |
| W-yellow | 0 | 0.0% | n/a |
| W-brown | 10 | 100.0% | 20.0% |
| R-healthy | 5 | n/a | 0.0% |
| R-brownspot | 10 | 100.0% | 10.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | n/a | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 8 | 2 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 3 | 5 | 2 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 1 | 9 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 97.1% | 32.4% | 34 |
| 0.5 | 80.0% | 32.1% | 28 |
| 0.6 | 77.1% | 29.6% | 27 |
| 0.7 | 60.0% | 28.6% | 21 |
| 0.8 | 48.6% | 29.4% | 17 |
| 0.9 | 37.1% | 23.1% | 13 |

#### center/no-tta/crop: own

No images in this group.

#### center/no-tta/crop: all

Images: 162 | accuracy 64.2% | macro recall 61.3% | crop confusion (model's top label on the wrong crop) 24.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 85.2% | 92.0% |
| W-yellow | 25 | 69.7% | 92.0% |
| W-brown | 25 | 81.0% | 68.0% |
| R-healthy | 25 | 73.3% | 44.0% |
| R-brownspot | 25 | 45.5% | 40.0% |
| R-blast | 25 | 41.5% | 68.0% |
| REJECT | 12 | 100.0% | 25.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 23 | 2 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 3 | 5 | 17 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 11 | 6 | 8 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 10 | 15 | 0 |
| R-blast | 0 | 0 | 0 | 4 | 4 | 17 | 0 |
| REJECT | 1 | 3 | 2 | 0 | 2 | 1 | 3 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 98.8% | 64.4% | 160 |
| 0.5 | 90.1% | 65.8% | 146 |
| 0.6 | 80.9% | 68.7% | 131 |
| 0.7 | 69.8% | 71.7% | 113 |
| 0.8 | 60.5% | 75.5% | 98 |
| 0.9 | 51.2% | 79.5% | 83 |

### center/no-tta/gate

#### center/no-tta/gate: internet

Images: 162 | accuracy 59.3% | macro recall 62.3% | crop confusion (model's top label on the wrong crop) 24.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 100.0% | 60.0% |
| W-yellow | 25 | 100.0% | 92.0% |
| W-brown | 25 | 88.2% | 60.0% |
| R-healthy | 25 | 55.6% | 20.0% |
| R-brownspot | 25 | 52.9% | 36.0% |
| R-blast | 25 | 53.1% | 68.0% |
| REJECT | 12 | 24.5% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 15 | 0 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 5 | 4 | 0 | 16 |
| R-brownspot | 0 | 0 | 0 | 0 | 9 | 15 | 1 |
| R-blast | 0 | 0 | 0 | 4 | 4 | 17 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 69.8% | 74.3% | 113 |
| 0.5 | 69.1% | 75.0% | 112 |
| 0.6 | 65.4% | 76.4% | 106 |
| 0.7 | 60.5% | 76.5% | 98 |
| 0.8 | 54.3% | 79.5% | 88 |
| 0.9 | 48.1% | 80.8% | 78 |

#### center/no-tta/gate: unseen

Images: 35 | accuracy 2.9% | macro recall 2.5% | crop confusion (model's top label on the wrong crop) 71.4%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | n/a | 0.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | n/a | 0.0% |
| R-brownspot | 10 | 100.0% | 10.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 0 | 0 | 0 | 5 |
| R-brownspot | 0 | 0 | 0 | 0 | 1 | 9 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 28.6% | 10.0% | 10 |
| 0.5 | 28.6% | 10.0% | 10 |
| 0.6 | 28.6% | 10.0% | 10 |
| 0.7 | 28.6% | 10.0% | 10 |
| 0.8 | 25.7% | 11.1% | 9 |
| 0.9 | 22.9% | 0.0% | 8 |

#### center/no-tta/gate: own

No images in this group.

#### center/no-tta/gate: all

Images: 162 | accuracy 59.3% | macro recall 62.3% | crop confusion (model's top label on the wrong crop) 24.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 100.0% | 60.0% |
| W-yellow | 25 | 100.0% | 92.0% |
| W-brown | 25 | 88.2% | 60.0% |
| R-healthy | 25 | 55.6% | 20.0% |
| R-brownspot | 25 | 52.9% | 36.0% |
| R-blast | 25 | 53.1% | 68.0% |
| REJECT | 12 | 24.5% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 15 | 0 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 23 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 5 | 4 | 0 | 16 |
| R-brownspot | 0 | 0 | 0 | 0 | 9 | 15 | 1 |
| R-blast | 0 | 0 | 0 | 4 | 4 | 17 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 69.8% | 74.3% | 113 |
| 0.5 | 69.1% | 75.0% | 112 |
| 0.6 | 65.4% | 76.4% | 106 |
| 0.7 | 60.5% | 76.5% | 98 |
| 0.8 | 54.3% | 79.5% | 88 |
| 0.9 | 48.1% | 80.8% | 78 |

### center/tta/plain

#### center/tta/plain: internet

Images: 162 | accuracy 58.0% | macro recall 60.5% | crop confusion (model's top label on the wrong crop) 24.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 48.4% | 60.0% |
| W-yellow | 25 | 95.7% | 88.0% |
| W-brown | 25 | 78.9% | 60.0% |
| R-healthy | 25 | 55.6% | 20.0% |
| R-brownspot | 25 | 55.6% | 40.0% |
| R-blast | 25 | 48.5% | 64.0% |
| REJECT | 12 | 37.9% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 15 | 0 | 0 | 0 | 0 | 1 | 9 |
| W-yellow | 1 | 22 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 1 | 9 |
| R-healthy | 15 | 1 | 0 | 5 | 3 | 1 | 0 |
| R-brownspot | 0 | 0 | 1 | 0 | 10 | 14 | 0 |
| R-blast | 0 | 0 | 0 | 4 | 5 | 16 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 95.7% | 59.4% | 155 |
| 0.5 | 90.7% | 61.2% | 147 |
| 0.6 | 80.2% | 66.2% | 130 |
| 0.7 | 75.3% | 68.9% | 122 |
| 0.8 | 63.6% | 68.9% | 103 |
| 0.9 | 43.2% | 75.7% | 70 |

#### center/tta/plain: unseen

Images: 35 | accuracy 2.9% | macro recall 2.5% | crop confusion (model's top label on the wrong crop) 71.4%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | 0.0% | 0.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | n/a | 0.0% |
| R-brownspot | 10 | 100.0% | 10.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 0 | 0 | 0 | 0 | 0 | 1 | 9 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 0 | 1 | 9 |
| R-healthy | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 1 | 9 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 88.6% | 3.2% | 31 |
| 0.5 | 85.7% | 3.3% | 30 |
| 0.6 | 71.4% | 0.0% | 25 |
| 0.7 | 60.0% | 0.0% | 21 |
| 0.8 | 57.1% | 0.0% | 20 |
| 0.9 | 22.9% | 0.0% | 8 |

#### center/tta/plain: own

No images in this group.

#### center/tta/plain: all

Images: 162 | accuracy 58.0% | macro recall 60.5% | crop confusion (model's top label on the wrong crop) 24.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 48.4% | 60.0% |
| W-yellow | 25 | 95.7% | 88.0% |
| W-brown | 25 | 78.9% | 60.0% |
| R-healthy | 25 | 55.6% | 20.0% |
| R-brownspot | 25 | 55.6% | 40.0% |
| R-blast | 25 | 48.5% | 64.0% |
| REJECT | 12 | 37.9% | 91.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 15 | 0 | 0 | 0 | 0 | 1 | 9 |
| W-yellow | 1 | 22 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 1 | 9 |
| R-healthy | 15 | 1 | 0 | 5 | 3 | 1 | 0 |
| R-brownspot | 0 | 0 | 1 | 0 | 10 | 14 | 0 |
| R-blast | 0 | 0 | 0 | 4 | 5 | 16 | 0 |
| REJECT | 0 | 0 | 1 | 0 | 0 | 0 | 11 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 95.7% | 59.4% | 155 |
| 0.5 | 90.7% | 61.2% | 147 |
| 0.6 | 80.2% | 66.2% | 130 |
| 0.7 | 75.3% | 68.9% | 122 |
| 0.8 | 63.6% | 68.9% | 103 |
| 0.9 | 43.2% | 75.7% | 70 |

### center/tta/crop

#### center/tta/crop: internet

Images: 162 | accuracy 63.0% | macro recall 59.5% | crop confusion (model's top label on the wrong crop) 24.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 79.3% | 92.0% |
| W-yellow | 25 | 68.8% | 88.0% |
| W-brown | 25 | 81.0% | 68.0% |
| R-healthy | 25 | 73.3% | 44.0% |
| R-brownspot | 25 | 47.8% | 44.0% |
| R-blast | 25 | 40.0% | 64.0% |
| REJECT | 12 | 100.0% | 16.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 23 | 2 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 1 | 22 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 4 | 4 | 17 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 11 | 5 | 9 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 11 | 14 | 0 |
| R-blast | 0 | 0 | 0 | 4 | 5 | 16 | 0 |
| REJECT | 1 | 4 | 2 | 0 | 2 | 1 | 2 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 98.8% | 62.5% | 160 |
| 0.5 | 90.7% | 64.6% | 147 |
| 0.6 | 77.2% | 70.4% | 125 |
| 0.7 | 71.6% | 72.4% | 116 |
| 0.8 | 61.1% | 77.8% | 99 |
| 0.9 | 50.0% | 84.0% | 81 |

#### center/tta/crop: unseen

Images: 35 | accuracy 31.4% | macro recall 27.5% | crop confusion (model's top label on the wrong crop) 71.4%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | 66.7% | 80.0% |
| W-yellow | 0 | 0.0% | n/a |
| W-brown | 10 | 100.0% | 20.0% |
| R-healthy | 5 | n/a | 0.0% |
| R-brownspot | 10 | 100.0% | 10.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | n/a | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 8 | 2 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 4 | 4 | 2 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 1 | 9 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 97.1% | 29.4% | 34 |
| 0.5 | 85.7% | 30.0% | 30 |
| 0.6 | 74.3% | 30.8% | 26 |
| 0.7 | 62.9% | 22.7% | 22 |
| 0.8 | 51.4% | 22.2% | 18 |
| 0.9 | 34.3% | 25.0% | 12 |

#### center/tta/crop: own

No images in this group.

#### center/tta/crop: all

Images: 162 | accuracy 63.0% | macro recall 59.5% | crop confusion (model's top label on the wrong crop) 24.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 79.3% | 92.0% |
| W-yellow | 25 | 68.8% | 88.0% |
| W-brown | 25 | 81.0% | 68.0% |
| R-healthy | 25 | 73.3% | 44.0% |
| R-brownspot | 25 | 47.8% | 44.0% |
| R-blast | 25 | 40.0% | 64.0% |
| REJECT | 12 | 100.0% | 16.7% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 23 | 2 | 0 | 0 | 0 | 0 | 0 |
| W-yellow | 1 | 22 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 4 | 4 | 17 | 0 | 0 | 0 | 0 |
| R-healthy | 0 | 0 | 0 | 11 | 5 | 9 | 0 |
| R-brownspot | 0 | 0 | 0 | 0 | 11 | 14 | 0 |
| R-blast | 0 | 0 | 0 | 4 | 5 | 16 | 0 |
| REJECT | 1 | 4 | 2 | 0 | 2 | 1 | 2 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 98.8% | 62.5% | 160 |
| 0.5 | 90.7% | 64.6% | 147 |
| 0.6 | 77.2% | 70.4% | 125 |
| 0.7 | 71.6% | 72.4% | 116 |
| 0.8 | 61.1% | 77.8% | 99 |
| 0.9 | 50.0% | 84.0% | 81 |

### center/tta/gate

#### center/tta/gate: internet

Images: 162 | accuracy 58.6% | macro recall 61.7% | crop confusion (model's top label on the wrong crop) 24.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.8% | 60.0% |
| W-yellow | 25 | 100.0% | 88.0% |
| W-brown | 25 | 88.2% | 60.0% |
| R-healthy | 25 | 55.6% | 20.0% |
| R-brownspot | 25 | 55.6% | 40.0% |
| R-blast | 25 | 51.6% | 64.0% |
| REJECT | 12 | 24.5% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 15 | 0 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 1 | 22 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 5 | 3 | 1 | 16 |
| R-brownspot | 0 | 0 | 0 | 0 | 10 | 14 | 1 |
| R-blast | 0 | 0 | 0 | 4 | 5 | 16 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 69.8% | 73.5% | 113 |
| 0.5 | 69.1% | 74.1% | 112 |
| 0.6 | 63.0% | 77.5% | 102 |
| 0.7 | 61.1% | 78.8% | 99 |
| 0.8 | 53.7% | 82.8% | 87 |
| 0.9 | 46.9% | 85.5% | 76 |

#### center/tta/gate: unseen

Images: 35 | accuracy 2.9% | macro recall 2.5% | crop confusion (model's top label on the wrong crop) 71.4%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 10 | n/a | 0.0% |
| W-yellow | 0 | n/a | n/a |
| W-brown | 10 | n/a | 0.0% |
| R-healthy | 5 | n/a | 0.0% |
| R-brownspot | 10 | 100.0% | 10.0% |
| R-blast | 0 | 0.0% | n/a |
| REJECT | 0 | 0.0% | n/a |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 0 | 0 | 0 | 5 |
| R-brownspot | 0 | 0 | 0 | 0 | 1 | 9 | 0 |
| R-blast | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 28.6% | 10.0% | 10 |
| 0.5 | 28.6% | 10.0% | 10 |
| 0.6 | 25.7% | 0.0% | 9 |
| 0.7 | 25.7% | 0.0% | 9 |
| 0.8 | 25.7% | 0.0% | 9 |
| 0.9 | 20.0% | 0.0% | 7 |

#### center/tta/gate: own

No images in this group.

#### center/tta/gate: all

Images: 162 | accuracy 58.6% | macro recall 61.7% | crop confusion (model's top label on the wrong crop) 24.7%

| class | support | precision | recall |
|---|---|---|---|
| W-healthy | 25 | 93.8% | 60.0% |
| W-yellow | 25 | 100.0% | 88.0% |
| W-brown | 25 | 88.2% | 60.0% |
| R-healthy | 25 | 55.6% | 20.0% |
| R-brownspot | 25 | 55.6% | 40.0% |
| R-blast | 25 | 51.6% | 64.0% |
| REJECT | 12 | 24.5% | 100.0% |

Confusion matrix (rows = truth, columns = prediction):

| truth \ pred | W-healthy | W-yellow | W-brown | R-healthy | R-brownspot | R-blast | REJECT |
|---|---|---|---|---|---|---|---|
| W-healthy | 15 | 0 | 0 | 0 | 0 | 0 | 10 |
| W-yellow | 1 | 22 | 2 | 0 | 0 | 0 | 0 |
| W-brown | 0 | 0 | 15 | 0 | 0 | 0 | 10 |
| R-healthy | 0 | 0 | 0 | 5 | 3 | 1 | 16 |
| R-brownspot | 0 | 0 | 0 | 0 | 10 | 14 | 1 |
| R-blast | 0 | 0 | 0 | 4 | 5 | 16 | 0 |
| REJECT | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

| threshold | coverage | accuracy on covered | images covered |
|---|---|---|---|
| 0.4 | 69.8% | 73.5% | 113 |
| 0.5 | 69.1% | 74.1% | 112 |
| 0.6 | 63.0% | 77.5% | 102 |
| 0.7 | 61.1% | 78.8% | 99 |
| 0.8 | 53.7% | 82.8% | 87 |
| 0.9 | 46.9% | 85.5% | 76 |

## Mistakes (first variant, for manual review)

| path | truth | predicted | confidence | model top label |
|---|---|---|---|---|
| images/internet/wheat_yellow_rust/jic_YellowRust1600.png | W-yellow | W-brown | 0.96 | Wheat___Brown_Rust |
| images/internet/wheat_brown_rust/iari_35.jpg | W-brown | REJECT | 0.69 | Corn___Common_Rust |
| images/internet/wheat_brown_rust/iari_26.jpg | W-brown | R-blast | 0.70 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_28.jpg | W-brown | R-blast | 0.77 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_44.jpg | W-brown | REJECT | 0.50 | Corn___Common_Rust |
| images/internet/wheat_brown_rust/iari_19.jpg | W-brown | R-blast | 0.97 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_6.jpg | W-brown | R-blast | 0.75 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_17.jpg | W-brown | REJECT | 0.55 | Corn___Common_Rust |
| images/internet/wheat_brown_rust/iari_36.jpg | W-brown | R-blast | 0.96 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_46.jpg | W-brown | R-blast | 0.94 | Rice___Leaf_Blast |
| images/internet/wheat_brown_rust/iari_3.jpg | W-brown | REJECT | 0.91 | Corn___Common_Rust |
| images/internet/wheat_healthy/iari_19.jpg | W-healthy | R-blast | 0.50 | Rice___Leaf_Blast |
| images/internet/wheat_healthy/iari_67.jpg | W-healthy | REJECT | 0.96 | Corn___Common_Rust |
| images/internet/wheat_healthy/iari_42.jpg | W-healthy | REJECT | 0.29 | Corn___Common_Rust |
| images/internet/wheat_healthy/iari_68.jpg | W-healthy | REJECT | 0.47 | Corn___Common_Rust |
| images/internet/wheat_healthy/iari_25.jpg | W-healthy | REJECT | 0.32 | Corn___Common_Rust |
| images/internet/wheat_healthy/iari_31.jpg | W-healthy | REJECT | 0.28 | Invalid |
| images/internet/wheat_healthy/iari_34.jpg | W-healthy | REJECT | 0.85 | Corn___Common_Rust |
| images/internet/wheat_healthy/iari_14.jpg | W-healthy | REJECT | 0.28 | Corn___Common_Rust |
| images/internet/rice_brown_spot/riceleafbd_311316953_1222914088643370_3433756191131106554_n.jpg | R-brownspot | R-blast | 0.69 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/riceleafbd_311026301_667593804714222_1324197971946391729_n.jpg | R-brownspot | R-blast | 0.72 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/riceleafbd_308308969_1158070344844591_368051609697725308_n.jpg | R-brownspot | R-blast | 0.81 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/riceleafbd_314496508_832188851450129_3949600698718863168_n.jpg | R-brownspot | R-blast | 0.91 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/riceleafbd_310116800_2633953446742264_5075079932730326382_n.jpg | R-brownspot | R-blast | 0.64 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/riceleafbd_312915611_5393961817379901_3138009470531982446_n.jpg | R-brownspot | R-blast | 0.58 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/riceleafbd_311202622_681717036612752_636487386220260721_n.jpg | R-brownspot | R-blast | 0.73 | Rice___Leaf_Blast |
| images/internet/rice_healthy/riceleafbd_IMG20231027084611.jpg | R-healthy | W-healthy | 0.99 | Wheat___Healthy |
| images/internet/rice_healthy/riceleafbd_IMG20231027082943.jpg | R-healthy | W-healthy | 0.96 | Wheat___Healthy |
| images/internet/rice_healthy/riceleafbd_IMG20231027090925.jpg | R-healthy | W-healthy | 0.97 | Wheat___Healthy |
| images/internet/rice_healthy/riceleafbd_IMG20231027091146.jpg | R-healthy | W-healthy | 1.00 | Wheat___Healthy |
| images/internet/rice_healthy/riceleafbd_IMG20231027083946.jpg | R-healthy | W-healthy | 0.87 | Wheat___Healthy |
| images/internet/rice_healthy/riceleafbd_IMG20231027091940.jpg | R-healthy | W-healthy | 0.99 | Wheat___Healthy |
| images/internet/rice_healthy/riceleafbd_IMG20231027083100.jpg | R-healthy | W-healthy | 0.93 | Wheat___Healthy |
| images/internet/rice_healthy/riceleafbd_IMG20231027084433.jpg | R-healthy | W-healthy | 1.00 | Wheat___Healthy |
| images/internet/rice_healthy/riceleafbd_IMG20231027092242.jpg | R-healthy | W-healthy | 0.98 | Wheat___Healthy |
| images/internet/rice_healthy/riceleafbd_IMG20231027090205.jpg | R-healthy | W-healthy | 0.59 | Wheat___Healthy |
| images/internet/rice_brown_spot/rl06b_brown_spot_(121).jpg | R-brownspot | R-blast | 0.93 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(246).jpg | R-brownspot | R-blast | 0.62 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(63).jpg | R-brownspot | REJECT | 0.49 | Invalid |
| images/internet/rice_brown_spot/rl06b_brown_spot_(180).jpg | R-brownspot | R-blast | 0.99 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(152).jpg | R-brownspot | R-blast | 0.79 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(70).jpg | R-brownspot | R-blast | 0.96 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(197).jpg | R-brownspot | R-blast | 0.96 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(76).jpg | R-brownspot | R-blast | 0.50 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(310).jpg | R-brownspot | R-blast | 0.99 | Rice___Leaf_Blast |
| images/internet/rice_brown_spot/rl06b_brown_spot_(248).jpg | R-brownspot | R-blast | 0.72 | Rice___Leaf_Blast |
| images/internet/rice_healthy/rl06h_healthy_(162).jpg | R-healthy | W-healthy | 0.93 | Wheat___Healthy |
| images/internet/rice_healthy/rl06h_healthy_(259).jpg | R-healthy | W-healthy | 0.68 | Wheat___Healthy |
| images/internet/rice_healthy/rl06h_healthy_(246).jpg | R-healthy | W-healthy | 0.49 | Wheat___Healthy |
| images/internet/rice_healthy/rl06h_healthy_(129).jpg | R-healthy | R-blast | 0.53 | Rice___Leaf_Blast |
| images/internet/rice_healthy/rl06h_healthy_(257).jpg | R-healthy | W-healthy | 0.87 | Wheat___Healthy |
| images/internet/rice_healthy/bd5_IMG_20241031_133852.jpg | R-healthy | R-brownspot | 0.94 | Rice___Brown_Spot |
| images/internet/rice_healthy/bd5_IMG_20241031_141009.jpg | R-healthy | R-brownspot | 0.95 | Rice___Brown_Spot |
| images/internet/rice_healthy/bd5_IMG_20241031_133838.jpg | R-healthy | R-brownspot | 0.50 | Rice___Brown_Spot |
| images/internet/rice_healthy/bd5_IMG_20241031_140204.jpg | R-healthy | R-brownspot | 0.86 | Rice___Brown_Spot |
| images/internet/rice_healthy/bd5_IMG_20241031_133656.jpg | R-healthy | W-healthy | 0.36 | Wheat___Healthy |
| images/internet/rice_leaf_blast/bd5_IMG_20241103_123336.jpg | R-blast | R-brownspot | 0.97 | Rice___Brown_Spot |
| images/internet/rice_leaf_blast/bd5_IMG20241103123941.jpg | R-blast | R-healthy | 0.42 | Rice___Healthy |
| images/internet/rice_leaf_blast/bd5_IMG_20241103_120932.jpg | R-blast | R-brownspot | 0.56 | Rice___Brown_Spot |
| images/internet/rice_leaf_blast/bd5_IMG20241103121121.jpg | R-blast | R-healthy | 0.77 | Rice___Healthy |
| images/internet/rice_leaf_blast/bd5_IMG_20241103_123542.jpg | R-blast | R-brownspot | 0.87 | Rice___Brown_Spot |
| images/internet/rice_leaf_blast/bd5_IMG20241103121952.jpg | R-blast | R-healthy | 0.34 | Rice___Healthy |
| images/internet/rice_leaf_blast/bd5_IMG_20241103_120711.jpg | R-blast | R-brownspot | 0.39 | Rice___Brown_Spot |
| images/internet/rice_leaf_blast/bd5_IMG_20241103_122532.jpg | R-blast | R-healthy | 0.73 | Rice___Healthy |
| images/internet/negative/soilmoist_20250427_202629.JPG | REJECT | R-brownspot | 0.15 | Rice___Brown_Spot |
| images/internet/negative/soilclass_IMG20231122151409.jpg | REJECT | W-brown | 0.77 | Wheat___Brown_Rust |
