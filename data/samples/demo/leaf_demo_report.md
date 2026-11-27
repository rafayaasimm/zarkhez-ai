# Leaf check on the demo photos (2026-11-27)

DEMO DATA ONLY: 22 public CC BY 4.0 photos in data/samples/demo. Gemini `gemini-3.5-flash-lite` (saved answers reused: 4, new calls: 18), model `crop_leaf_diseases_vit_ft`, threshold 0.7. 66 s.

These photos were picked partly because the model alone got them right, so this is a demo check, not a fair accuracy number (see data/eval/report.md for that).

| | result |
|---|---|
| **App gives the expected outcome** (right label, or retake / not_sure where expected) | **20 of 22 (91%)** |
| Confident/healthy answers that are right | 16 of 16 |
| Gemini alone right | 19 of 22 |
| Model alone in-crop label right (leaf photos) | 18 of 18 |
| Verdicts | confident 12, healthy 4, not_sure 2, retake 4 |

## Photos that did not give the expected outcome

- `wheat_healthy/jic_Healthy17.png`: expected Wheat___Healthy, got retake (The photo is not clear enough to judge. Please take a clearer, closer photo of a single wheat leaf showing symptoms clearly.)
- `wheat_healthy/jic_Healthy724.png`: expected Wheat___Healthy, got not_sure (Model says Wheat___Healthy, Gemini says Wheat___Yellow_Rust: they disagree.)
