# Zarkhez AI

**Zarkhez** means "fertile" in Urdu. Zarkhez AI is a multi-agent assistant for small **wheat and rice** farmers
around Chiniot and Faisalabad, Pakistan. Built for the Google AI Agentathon 2026 (track: Automating Boring Stuff).

The farmer records an Urdu / Punjabi / Roman-Urdu voice note (or types), adds a leaf photo and optionally a
spray-bottle photo. Zarkhez AI answers with one short Urdu instruction (text + voice) that covers:

- **Water or wait?** 7-day forecast (Open-Meteo MCP) + FAO-56 crop water use
- **What is wrong with the leaf?** fine-tuned ViT disease model + OpenCV damage % + Gemini second opinion
- **Is this the right spray type?** Gemini reads the label, a rule table decides
- **When is it safe to spray?** wind and rain in the next hours

It then writes a line to the farm log (file-system MCP) and, only if the farmer agrees, an evidence report for
the agriculture officer.

**Agents:** Advisor (boss, Google ADK + Gemini), Listener, Weather & water, Leaf check, Spray check.
**Rule:** Gemini understands; plain, unit-tested Python decides (water maths, spray window, safety rules).
The app never gives a chemical dose; it names only the product type and says to follow the label and confirm
with the agriculture officer.

Full spec: [CLAUDE.md](CLAUDE.md). Build log and test results per phase: [PROGRESS.md](PROGRESS.md).

## Live demo

https://diaphragm-robin-hash.ngrok-free.dev/

The demo runs from a laptop through ngrok. It is only up while the backend and ngrok are running on that laptop,
and the link may change after a restart.

## Run locally

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
copy .env.example .env   # then put your own GOOGLE_API_KEY in .env (never commit it)
cd web; npm install; npm run build; cd ..
.venv\Scripts\uvicorn backend.main:app --port 8080
```

Needs Python 3.11, Node.js 20 (`npx` runs the two MCP servers) and ffmpeg. Tests: `.venv\Scripts\python -m pytest -q`.

## Demo data

Everything below is **sample / demo data**, not data from real farms. Per-file sources and licences are in
`data/samples/manifest.csv` and `data/samples/demo/demo_manifest.csv`.

### What is in the repo

| Path | What it is | Real or synthetic |
|---|---|---|
| `data/samples/wheat/`, `data/samples/rice/` | 14 leaf photos (wheat healthy / yellow rust / brown rust, rice healthy / brown spot / leaf blast) | Real photos from Wikimedia Commons, iNaturalist and Hugging Face datasets (Project-AgML). Licences per file: CC BY-SA 4.0, CC BY-SA 3.0, CC BY 3.0 US, CC BY 4.0, CC BY, CC0, public domain. Labels come from the source titles/datasets or were judged by eye (noted per row). |
| `data/samples/demo/` | 22 demo test photos (3 per class, 2 soil and 1 cotton photos for "retake", 1 wheat-on-black-cloth photo for "not sure") with the model's saved output (`demo_manifest.csv`, `leaf_demo_results.csv`, `leaf_demo_report.md`) | Real photos from public CC BY 4.0 datasets: John Innes Centre wheat images (zenodo.org/records/7573133), RiceLeaf-06-2777, RiceLeafBD, RiceLeafDisease-BD5, IARI wheat leaf rust, Soil Moisture dataset, CoSEV cotton (Mendeley Data). None was used to train the model. Present them as "public dataset samples", not our own field photos. |
| `data/samples/bottles/bottle_insecticide_01.jpg`, `_02.jpg`, `bottle_herbicide_01.jpg` | Spray-bottle photos (US garden products) | Real photos, Flickr, CC BY 2.0 (Chris Alberti) |
| `data/samples/bottles/bottle_fungicide_01.jpg` to `_03.jpg` | Fungicide product photos | Real product images supplied by the project owner (they look like online-shop listings). Used with the owner's stated permission; no written licence or source URL on file. |
| `data/samples/bottles/bottle_fungicide_SYNTHETIC_01.jpg` | Fungicide bottle label | **Synthetic**: drawn with Pillow, fictional product |
| `data/samples/blurry/wheat_blurry_SYNTHETIC_01.jpg` | Blurry leaf photo for the "retake" path | **Synthetic**: strong Gaussian blur of a John Innes Centre yellow-rust photo (CC BY 4.0, derived) |
| `data/samples/voice/` (3 `.m4a`) | Urdu voice notes: water question (wheat), disease question (wheat), spray question (rice) | Real recordings made by the project owner for this project. **Not committed** to git (personal voice). |
| `data/samples/forecast_chiniot.json` | A saved Open-Meteo forecast for Chiniot, used as an offline fallback and in tests | Real API output, saved once |
| `backend/demo/*.json` | 4 saved full runs (`wheat_wrong_spray`, `rice_healthy_dry`, `water_voice`, `blurry_photo`) served by `GET /api/demo/{name}` | Real recorded outputs of the ADK agent with live Gemini calls (2026-11-27). They are replays, not live runs, when shown from the demo menu. |

Image files under `data/samples/` are mostly ignored by git (see `.gitignore`); the committed media are the three
user-supplied fungicide images and the PNG demo photos. The CSV manifests are committed.

### How the accuracy numbers were measured

Source: `data/eval/report.md` (script `backend/scripts/eval_disease.py`, leaf decision script
`backend/scripts/eval_leaf.py`). Images are not committed; `data/eval/manifest.csv` lists each one with its
source and licence.

- **Test set:** 162 internet photos, all CC BY 4.0 (25 per class for the 6 wheat/rice classes + 12 photos that
  should be rejected: soil and other crops). None of them was used for training.
- **Training (fine-tune):** 441 CC BY 4.0 photos, listed in `data/train/manifest.csv` (that file also keeps 360
  extra rows from a rejected second fine-tune). No overlap with the test set.
- **"Unseen" group:** 35 of the 162 test photos come from 3 sources (IARI, RiceLeaf-06 brown spot, RiceLeaf-06
  healthy) that were never used for training at all. This is the most honest number.
- **Metrics** (fine-tuned model vs the original Hugging Face model):

| | original | fine-tuned |
|---|---|---|
| Plain accuracy, all 162 | 59.3% | 79.0% |
| Crop-restricted accuracy, all 162 | 61.7% | 85.2% |
| Plain accuracy, unseen 35 | 5.7% | 22.9% |
| Crop-restricted accuracy, unseen 35 | 28.6% | 48.6% |
| App gate at threshold 0.7: confident answers right / share answered, all 162 | 79.4% / 63.0% | 94.8% / 71.0% |
| Same, unseen 35 | 2 of 35 answered | 66.7% / 34.3% |

"Crop-restricted" = best label among the farmer's crop only. "App gate" = the model answers only when its
score is at least 0.7; otherwise the app says "not sure".

- **Combined leaf check (model + Gemini + decision rules):** measured on a stratified random sample of
  30 of the 162 photos (seed 7): 13 photos got a confident or healthy answer and all 13 were right; 6 of 6
  reject photos were not answered. The sample is small, so each percentage moves a lot with one photo.
- **Limits:** all numbers are on internet photos; no hold-out of our own phone photos yet. Same-source test
  photos can be near-duplicates of training photos, so the "all 162" numbers are optimistic. Still weak on
  wheat leaves on black cloth and on RiceLeaf-06 brown spot.
