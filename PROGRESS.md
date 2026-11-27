# Zarkhez AI progress

## Phase 0: Setup and environment check (2026-11-26)

### Done
- Folder structure from CLAUDE.md section 4 (project root is `E:\zarkhez ai`).
- `.gitignore`, `.env.example` (names only), `requirements.txt` (CPU torch via the PyTorch CPU index), `.env` copied from the example (user filled `GOOGLE_API_KEY`).
- Python 3.11.16 venv at `.venv` (Python 3.11 installed with `uv python install 3.11`; system default is 3.15). All requirements installed (torch 2.15.0+cpu, transformers 5.24.1, google-genai, google-adk 2.15.1, mcp 2.3.0).
- Node.js v26.13.1 LTS / npx 11.20.0 from the official nodejs.org zip (checksum verified) in `%LOCALAPPDATA%\Programs\node-v26.13.1-win-x64`, on user PATH (winget MSI failed with Windows Installer error 2503).
- ffmpeg 9.0.2 installed with winget (`Gyan.FFmpeg`), on user PATH.
- `backend/scripts/check_env.py` written and run. Last full output in `files/check_env_output.txt` (not committed).

### check_env result: 13 PASS, 0 FAIL (final run 2026-11-26 17:45 UTC, GEMINI_MODEL=gemini-3.5-flash-lite)

Gemini model choice: at 17:43 UTC a one-line test on this key gave
OK: `gemini-3.5-flash-lite`, `gemini-3.1-flash-lite`, `gemini-flash-lite-latest`, `gemini-3-flash-preview`;
503 high demand: `gemini-3.5-flash`, `gemini-3.6-flash`, `gemini-3.8-flash`;
429 quota exhausted: `gemini-flash-latest`, `gemini-3.7-flash`, `gemini-pro-latest`, `gemini-3.1-pro-preview`.
Picked `gemini-3.5-flash-lite` (newest working, non-preview). Backup if needed: `gemini-3-flash-preview` (full Flash, but preview).
Set in `.env` and `.env.example` (no `config.py` yet; that comes with a later module).

Earlier run (before the model switch): 12 PASS, 1 FAIL
| Check | Result |
|---|---|
| Python 3.11 | PASS (3.11.16) |
| ffmpeg on PATH | PASS (9.0.2) |
| node >= 20 / npx | PASS (v26.13.1 / 11.20.0) |
| GOOGLE_API_KEY present | PASS |
| Gemini model list | PASS (49 models support generateContent; `gemini-flash-latest` and `gemini-3.8-flash` listed) |
| GEMINI_MODEL test call | FAIL, Google-side overload: 503 "high demand" / 504 DEADLINE_EXCEEDED on `gemini-flash-latest` and `gemini-3.8-flash` (retried 4 times, 17:25 to 17:38 UTC). Key authenticates. `gemini-2.5-flash` is 404 "no longer available to new users"; stay on newer models. |
| HF model download + load | PASS (ViTForImageClassification, 5,526,925 params; config.json, model.safetensors, preprocessor_config.json; no ONNX file in the repo) |
| Open-Meteo MCP | PASS (17 tools) |
| file-system MCP (`farm_records`) | PASS (16 tools) |
| Open-Meteo REST, Chiniot (31.72, 72.98) | PASS (7 days, 168 hourly rows) |

### Real model labels (`wambugu71/crop_leaf_diseases_vit`, `id2label`, 13 classes)
```
0: 'Corn___Common_Rust'
1: 'Corn___Gray_Leaf_Spot'
2: 'Corn___Healthy'
3: 'Invalid'
4: 'Potato___Early_Blight'
5: 'Potato___Healthy'
6: 'Potato___Late_Blight'
7: 'Rice___Brown_Spot'
8: 'Rice___Healthy'
9: 'Rice___Leaf_Blast'
10: 'Wheat___Brown_Rust'
11: 'Wheat___Healthy'
12: 'Wheat___Yellow_Rust'
```

### MCP tool names
Open-Meteo MCP (`npx -y -p open-meteo-mcp-server open-meteo-mcp-server`), 17 tools:
`weather_forecast, weather_archive, air_quality, marine_weather, elevation, flood_forecast, geocoding, dwd_icon_forecast, gfs_forecast, meteofrance_forecast, ecmwf_forecast, jma_forecast, metno_forecast, gem_forecast, seasonal_forecast, climate_projection, ensemble_forecast`
- Main one: `weather_forecast(latitude*, longitude*, hourly[], daily[], timezone, forecast_days, ...)`.

File-system MCP (`npx -y @modelcontextprotocol/server-filesystem <abs farm_records>`), 16 tools:
`read_file, read_text_file, read_media_file, read_multiple_files, write_file, append_file, edit_file, create_directory, list_directory, list_directory_with_sizes, directory_tree, move_file, copy_file, search_files, get_file_info, list_allowed_directories`
- Farm log: `append_file(path*, content*)`; reports: `write_file(path*, content*)`.

### Known limits / notes
- mcp 2.x uses `tool.input_schema` (snake_case), not `inputSchema`.
- Windows HF cache cannot use symlinks (harmless warning).
- Dev PC internet is slow (~60-90 kB/s).
- Terminals opened before the Node/ffmpeg install need a restart to see the new PATH.
- The 429s suggest this key has low per-model quotas; watch for RESOURCE_EXHAUSTED during the eval/demo and keep fallbacks flagged in `warnings`.

## Sample data (data/samples/), added 2026-11-26

Not a phase module. Web and synthetic **sample data** for demos and smoke tests.
It is not the team's own data and must never be presented as such.

### What is there (details in data/samples/manifest.csv)
- Wheat leaf photos (7): 3 healthy, 2 yellow rust, 2 brown rust.
- Rice leaf photos (7): 2 healthy, 3 brown spot, 2 leaf blast.
- Spray bottles (7): 2 insecticide and 1 herbicide (CC BY 2.0, US garden products); 3 fungicide
  images supplied by the user, who states they have permission (source URLs and authors unknown);
  1 **SYNTHETIC** fungicide label (drawn, fictional product).
- Voice notes (3): real Urdu recordings supplied by the user (.m4a), replacing the synthetic ones.
  Checked 2026-11-26: audible, no real clipping problem, Gemini understood topic and crop of all three.
- Media files are git-ignored, except the 3 user-supplied fungicide images (user asked for this);
  those and the manifest are meant to be committed.

### Checked
- Every photo was looked at by eye. Disease labels come from the source (title, dataset label or
  taxon); no plant pathologist has verified them. "Healthy" on wheat_healthy_02/03 and wheat_healthy_01
  was judged by eye. wheat_yellow_rust_02: host plant not verified.
- Rice note re-recorded 2026-11-26: brown spots, asks when to spray (matches the script). Its auto
  transcript still came back in Devanagari (the Listener should ask for Urdu script and handle this).

### Known limits / still needed from the user
- **The CLAUDE.md section 7 hold-out still needs real phone photos from the team.** Web images and the
  public rice datasets may overlap the disease model's training data, so results on them can look
  better than reality. These samples are not the data/eval set either.
- Source URLs for the 3 user-supplied fungicide images, and ideally the team's own sharp phone photos
  of local bottles.
- Optional: Punjabi, Roman-Urdu and noisy outdoor voice notes.
- CC BY / CC BY-SA files need attribution (author column) if shown publicly.
- ffmpeg was not found on the Bash PATH on this machine (needed from Phase 0 / Phase 5). Since fixed: ffmpeg 9.0.2 installed in Phase 0 (restart the shell to pick up PATH).

## Phase 1: Disease model and evaluation (2026-11-26)

### Done
- `ml model.zip` from the user = the official `wambugu71/crop_leaf_diseases_vit` files (model.safetensors SHA-256
  1f91c903...314b2 matches the Hub). Copied to `models/crop_leaf_diseases_vit/`; `disease.py` loads it locally, else
  from the Hub. Weights are git-ignored (Dockerfile must copy or download them).
- `backend/schemas.py` (DiseasePrediction, LabelScore), `backend/config.py` (disease settings), `pytest.ini`.
- `backend/tools/disease.py`: model + own image processor loaded once; full softmax over 13 labels; top-3;
  crop_of_top; category (Invalid -> not_a_leaf, corn/potato -> other_crop, healthy, rust/spot/blast/blight ->
  fungal_disease); in-crop label/score renormalised over the farmer's crop; EXIF rotation fix; TTA flag
  (original + flip); crop_mode full/center; never raises (fallback with `error` set).
- `backend/scripts/eval_disease.py`: accuracy, per-class P/R, confusion matrix, crop confusion, accuracy +
  coverage at 0.4..0.9, internet vs own groups, per-source table, mistakes list -> `data/eval/report.md`,
  per-image `data/eval/predictions.csv`. Variants: full/center x TTA on/off x plain/crop/gate scoring.
- `backend/scripts/fetch_eval_images.py` (+ `remote_zip.py`, HTTP Range reads of single files from big zips):
  162 CC BY 4.0 photos from 8 datasets (25 per class + 12 negatives), sources/licences in `data/eval/manifest.csv`,
  guide in `data/eval/README.md`. Wikimedia Commons is unreachable from this network.
- `tests/test_disease.py`: 19 passed (label mapping incl. the real id2label, crop-restriction maths,
  cross-crop rescue, fallback on a bad file, real prediction + TTA on a JIC yellow rust photo: 0.996).

### Eval result, original model (internet photos only; no own photos yet)
- Raw accuracy ~59-64% for every variant, far below the model card's 98%. Weak on rice brown spot vs blast,
  healthy rice (called wheat), wheat leaves on black cloth. TTA / centre crop change only a few photos;
  "crop to leaf" made it worse and was removed.

### Fine-tuning (user approved 2026-11-26; CLAUDE.md updated)
- `backend/scripts/fetch_train_images.py`: 441 CC BY 4.0 training photos (shrunk to 448 px) in `.cache/train/`,
  record in `data/train/manifest.csv`. No overlap with data/eval; sources iari, rl06b, rl06h never used
  for training (reported as group "unseen").
- `backend/scripts/train_disease.py`: full fine-tune, 13-class head kept, class-balanced, augmentation,
  AdamW + cosine + label smoothing. CPU, ~15 s per epoch; best epoch 3 (validation 94.1% vs 64.7%).
  Saved to `models/crop_leaf_diseases_vit_ft/` (weights committed, model card with data credits).
- `eval_disease.py --model-dir ...` compares models; `data/eval/report.md` = comparison + full fine-tuned report.

| | original | fine-tuned |
|---|---|---|
| Plain accuracy, all 162 | 59.3% | 79.0% |
| Gate t=0.7 precision / coverage, all 162 | 79.4% / 63.0% | 94.8% / 71.0% |
| Gate t=0.7, unseen 35 | 2 of 35 answered | 66.7% / 34.3% |

- Chosen (config.py): fine-tuned model, full image, no TTA, threshold 0.7. `pytest`: 19 passed.

### Known limits / needs the user
- Own phone-photo hold-out (data/eval/images/own/...) still missing; all numbers are internet photos.
- Same-source test photos may be near-duplicates of training photos, so "all 162" is optimistic; quote "unseen".
- Still wrong: wheat leaves on black cloth (IARI) and RiceLeaf-06 brown spot (3/10).
- Phase 10 Dockerfile must COPY models/crop_leaf_diseases_vit_ft (else disease.py falls back to the original from the Hub).

### Demo photo set (2026-11-27)
- `data/samples/demo/`: 22 public CC BY 4.0 test photos (3 per class, 2 soil "retake", 1 cotton "retake",
  1 wheat-on-black-cloth "not sure"), with the fine-tuned model's re-run output in `demo_manifest.csv`,
  credits and labelling note in `README.md`, preview `demo_contact_sheet.jpg`. None used in training.
  Present them as "public dataset samples", not own field photos.

### Try: + 360 rice photos from HF ashu010/agridrone-data (2026-11-26)
- Rice_Leaf_AUG only (wheat folders mislabelled). Candidate `models/crop_leaf_diseases_vit_ft2` (not committed).
- Gate t=0.7: all 162 94.1% / 72.8% (current 94.8% / 71.0%); unseen 35: 8 right of 13 answered (current 8 of 12).
- No gain on unseen sources -> NOT adopted; config still uses crop_leaf_diseases_vit_ft. The 360 rows stay in
  data/train/manifest.csv (source hfagri_*); drop them before a future retrain if not wanted.

## Phase 2: Leaf check (2026-11-27)

### Done
- `backend/gemini.py`: one shared google-genai client from env; `ask_json(parts, schema_model)` with
  `response_mime_type="application/json"` + `response_schema`; 20 s timeout, SDK retries off, our own 1 retry
  (2 s pause); returns None on any failure, reason in `gemini.last_error` (no key in it).
- `backend/schemas.py`: `LeafMeasure`, `LeafCheck`, `LeafResult`.
- `backend/tools/leaf.py`:
  - `measure`: resize to 600 px wide, HSV, background = S < 0.22 or V < 0.18, green hue 35-85, yellow/brown 7-34,
    lesion_pct = lesion / (green + lesion); `files/<run_id>/leaf_marked.jpg` with lesion pixels red.
  - `gemini_check`: photo shrunk to 1024 px, multiple choice over the farmer's crop labels + `none` (enum in the
    response schema), cautious-plant-doctor system prompt (Punjab, only what is visible, never doses).
    Failure -> `LeafCheck(error=...)`.
  - `decide_leaf`: section 6 rules in order retake -> not_sure -> healthy -> confident. Extra: model error or no
    Gemini answer -> not_sure (no second opinion = no certainty). not_sure keeps the model's guess as `label` but
    `category="unknown"` so the spray check will say ask_officer.
- `backend/scripts/eval_leaf.py` (stratified sample by default, Gemini answers cached in
  `data/eval/leaf_checks.jsonl`), writes the leaf section at the top of `data/eval/report.md`.
- `backend/scripts/smoke_leaf.py`. `tests/test_leaf.py`: 22 tests (every decision branch, measure on synthetic
  images with a known yellow area, fake-Gemini parsing/fallback, ask_json retry). `pytest`: 41 passed (42 after the soil fix).

### Combined eval: SAMPLE of 30 of 162 (4 per class + 6 reject, seed 7), gemini-3.5-flash-lite, 0 Gemini failures
| | sample 30 | unseen 5 |
|---|---|---|
| Gemini alone accuracy | 73.3% | 40.0% |
| Model alone, gate t=0.7 | 17 of 18 answered right | 1 of 1 |
| **Combined: confident/healthy answers right** | **13 of 13** | 1 of 1 |
| Combined: answered | 43.3% | 20.0% |
| not_sure / retake | 36.7% / 20.0% | 80.0% / 0% |
| Reject photos not answered | 6 of 6 | - |
- Gemini is weak on wheat healthy (1/4, calls them rust) and wheat brown rust (1/4, calls it yellow rust).
- Combining removes the model's one wrong answer but answers fewer photos (43% vs 60%).
- Smoke (demo jic_YellowRust201, wheat): confident Wheat___Yellow_Rust, model 0.995, Gemini agrees, 10 s.

### Known limits
- ~~lesion_pct unreliable on field photos~~ FIXED 2026-11-27 (user asked): `leaf_region()` limits counting to the
  green leaf area (closing 15 px so spots inside the leaf count, drop green bits < 0.5% of the image, fill enclosed
  holes up to 5% of the image). Soil photos 100% -> 0%; brown-rust field photo 86.8% -> 22.7%; yellow-rust 51% -> 18.4%.
  New test `test_measure_ignores_brown_soil_and_straw_around_the_leaf`; pytest 42 passed. Re-run used cached Gemini
  answers only (`eval_leaf.py --cached-only`, 0 new calls); verdicts unchanged (measure does not feed the decision).
- Still rough: straw/rice grains touching a leaf get counted; dark centres of rice brown spots are not counted (only
  rims, hue < 7 or V < 0.18); warm sunset light makes healthy wheat jic_Healthy763 read 60% (few pixels count as green).
  lesion_pct is a rough damage hint, not a measurement.
- User asked to save Gemini quota: full 162-photo Gemini run NOT done; no new Gemini calls without asking.
- Sample is small (30 photos); the full 162-photo run costs ~130 more Gemini calls (`--all`).
- One 503 on the first call, recovered by the retry.

### Leaf check on the demo photos (2026-11-27, DEMO DATA ONLY)
- `backend/scripts/eval_leaf_demo.py` -> `data/samples/demo/leaf_demo_report.md` + `leaf_demo_results.csv`.
  Reused 4 saved Gemini answers, 18 new calls (user asked for demo accuracy only, save Gemini quota).
- Expected outcome on 20 of 22 (91%); confident/healthy answers right 16 of 16; Gemini alone 19 of 22; model alone 18 of 18.
- Misses (both safe, no wrong advice): wheat_healthy/jic_Healthy17 -> retake (Gemini: photo not ok),
  wheat_healthy/jic_Healthy724 -> not_sure (Gemini says yellow rust). Demo photos were picked partly because the
  model got them right, so this is a demo check, not a fair accuracy number.

## Phase 3: Weather and water (2026-11-27)

### Done
- `backend/config.py`: Open-Meteo URL, 20 s timeout, Chiniot (31.72, 72.98) and Faisalabad (31.42, 73.08), Kc table
  (spec values, approximate FAO-56, comment with source), water and spray-window thresholds from section 6.
- `backend/schemas.py`: `DayWeather`, `HourWeather`, `Forecast` (one internal shape), `DayWater`, `SprayWindow`, `WaterResult`.
- `backend/tools/weather.py` (no Gemini):
  - `fetch_forecast_json` / `get_forecast_direct`: Open-Meteo REST, Asia/Karachi, 7 days, the daily and hourly fields
    from PROMPTS.md, km/h wind; 20 s timeout + one retry; on failure falls back to the saved Chiniot sample with
    `source="sample-offline"` and a SAVED SAMPLE warning.
  - `normalise`: accepts the REST dict, an MCP tool result (`content[].text` JSON, `structuredContent`, or the mcp
    object) or JSON text. Never raises; missing values -> None + warnings.
  - `water_and_spray`: section 6 water rule; rice reply adds the standing-water note; unknown stage -> default
    tillering + warning; no forecast -> `wait` + warning.
  - `find_spray_window`: start hours 06:00-17:00 from the current hour to +72 h; the start hour and the next 6 hours
    must ALL have wind < 15 km/h, rain < 0.2 mm, probability < 30 %. Missing hourly values count as unsafe.
- `data/samples/forecast_chiniot.json`: real Open-Meteo response for Chiniot fetched 2026-11-27 (7 days, 168 hours).
- `backend/scripts/smoke_weather.py [--save-sample]`. `tests/test_weather.py`: 24 tests. `pytest`: 66 passed.

### Smoke (live, 2026-11-27 ~02:50 PKT): dry week, ET0 1.3-2.3 mm/day, max wind 4-8 km/h, 0 mm rain
| | crop use 7d | decision | spray window |
|---|---|---|---|
| Chiniot wheat tillering | 10.0 mm | no_water_needed | Fri 27 Nov 06:00 |
| Chiniot rice tillering | 14.7 mm | no_water_needed | Fri 27 Nov 06:00 |
| Faisalabad wheat tillering | 10.4 mm | no_water_needed | Fri 27 Nov 06:00 |
| Faisalabad rice tillering | 15.3 mm | no_water_needed | Fri 27 Nov 06:00 |

### Known limits
- Rule looks only at the next 7 days, not at soil moisture or the last irrigation. In winter (ET0 ~2 mm/day) wheat
  at Kc 0.75 uses ~10 mm/week, so the 20 mm rule never says "water" for wheat in Nov-Jan, even though the first
  irrigation is usually due ~3 weeks after sowing. Needs a user decision (e.g. ask "days since last watering").
- Rice tillering in late November is not a real season case (rice is harvested by October); shown because the test
  asked for it.
- Wind rule uses 10 m hourly mean wind, not gusts. The MCP path (Phase 7) must request the same fields and km/h.

### Added 2026-11-27 (user approved): optional "days since last watering"
- `water_and_spray(..., days_since_water=None)`. Unknown (None) -> the section 6 rule exactly as before.
- Known -> order: rain_3d >= 5 mm still -> wait; else soil_used = Kc x mean forecast ET0 x days + crop use of the
  next 2 days - 0.8 x rain of the next 2 days; > `SOIL_READY_WATER_MM` (wheat 35, rice 30, approximate FAO-56 RAW,
  comment in config.py) -> water_within_2_days, else no_water_needed. Replaces the 7-day net rule (so "watered
  yesterday" is not told to water in a hot week). Bad values (negative, not a number) are ignored with a warning.
- New fields on `WaterResult`: `days_since_water`, `soil_used_mm`.
- 8 new tests (wheat in winter: 24 days -> water, 10 days -> no; just watered overrides hot week; rain still wins;
  rain in the next 2 days counted; rice limit; bad input). `pytest`: 74 passed.
- Saved Chiniot sample, wheat tillering: unknown -> no_water_needed; 10 days -> no (17.5 mm); 21 days -> no
  (33.3 mm); 25 days -> water within 2 days (39.0 mm). Switch-over is at about 22-23 days.
- Limit: assumes the past days were like the coming week (no weather history used). The listener (Phase 5) and the
  screen must ask for this number; until then it is unknown.

## Phase 4: Bottle and spray rules (2026-11-27)

### Done
- `backend/schemas.py`: `BottleInfo` (product_name, active_ingredient, product_type, label_readable, plus
  type_words_seen, type_source, warnings, error) and `SprayResult` (verdict, reason_en, category, product_type,
  needed_type, officer_line).
- `backend/tools/bottle.py` `read_bottle(image_path)`: one Gemini call (JSON schema). Gemini only COPIES: product name
  and active-ingredient names exactly as printed (null if not visible), and the words on the label that say the
  product type. Plain code then decides `product_type`: label type words (English + Urdu) -> known active ingredients
  table -> Gemini's guess (flagged in warnings). Two types on one label -> unknown. Unreadable label -> unknown.
  "Readable" but nothing copied -> marked unreadable. Strengths ("64%", "250 g/L") are stripped from
  active_ingredient so no chemical amount is ever passed on. Gemini failure / bad photo -> label_readable=False,
  unknown, `error` + "FALLBACK" warning.
- `backend/tools/spray_rules.json` (section 6 table) and `backend/tools/spray.py` `check_spray(category, product_type)`:
  healthy -> not_needed; category not in table (unknown, not_a_leaf, other_crop) -> ask_officer; sick + no bottle ->
  need_bottle; sick + type unknown -> need_bottle (clearer label photo); same type -> match; else wrong_type.
  Reasons name only product types, never a dose; officer line on every verdict except not_needed.
- `tests/test_spray.py`: 42 tests, every verdict, rule file = section 6, no digits in any reason, bottle helpers and
  read_bottle with a fake Gemini (no real calls). `pytest`: 116 passed.
- `backend/scripts/smoke_bottle.py [image ...]` (default: the 3 user-supplied fungicide photos).

### Smoke (gemini-3.5-flash-lite, 2026-11-27; output in files/smoke_bottle_run1.txt and _run2.txt)
| photo | product_name | active_ingredient | type (source) | vs fungal disease | vs insect pest |
|---|---|---|---|---|---|
| bottle_fungicide_01 (Thinker) | THINKER | Metalaxyl + Mancozeb | fungicide (ingredient) | match | wrong_type |
| bottle_fungicide_02 (Magical Grow) | Magical Grow Sulfur Plant Fungicide | Sulfur | fungicide (label words) | match | wrong_type |
| bottle_fungicide_03 (SPRT FungiXpert) | FungiXpert | None (none printed) | fungicide (label words) | match | wrong_type |
- Run 1: photo 02 got 503 overload twice -> flagged FALLBACK (unknown -> need_bottle), as designed; re-run alone
  succeeded. Photo 03 recovered on the retry. 6 Gemini API calls in total.
- Checked by eye: names and ingredients match the photos; nothing invented.

### Known limits
- Only fungicide photos were read with Gemini (user asked for 3; quota saved). The 3 web photos (2 insecticide,
  1 herbicide, US garden products) and the synthetic one are not run yet: `smoke_bottle <paths>`.
- Thinker's Urdu name (تھنکر) is printed too; Gemini returned the English one. Either is "as printed".
- Magical Grow: Gemini included the descriptive words in the name ("... Sulfur Plant Fungicide"); still copied text.
- A Gemini outage gives the same need_bottle reason as a blurry label ("send a clearer photo"); the warning says
  which it was. The boss agent should use the warning when writing the reply.
- insect_pest / weed / nutrient_deficiency are in the table, but nothing upstream produces them yet (the leaf model
  only knows fungal diseases and healthy).

### Added 2026-11-27 (user asked): Roman-Urdu product name
- `BottleInfo` has `product_name_urdu` (Urdu-script name copied from the label, if printed) and `product_name_roman`
  (the printed name written in Roman Urdu, for the Urdu reply/voice later). `product_name` stays exactly as printed.
- Plain-code checks: no printed name -> no Roman name; Roman name must be Latin letters; an "Urdu" name without Urdu
  letters is dropped; an English name is reused as the Roman name if Gemini gives none.
- 5 new tests (fake Gemini). `pytest`: 121 passed.
- Re-run on the 3 fungicide photos (3 calls, no 503s; files/smoke_bottle_run3.txt):
  01 THINKER / تھنکر / Thinker; 02 Sulfur / - / Sulfur; 03 FungiXpert / - / FungiXpert. All still fungicide -> match.
- Note: for photo 02 Gemini now gave "Sulfur" as the name (last run: "Magical Grow Sulfur Plant Fungicide"). Both are
  printed on the pack; which words count as "the name" varies between runs on a pack with no clear brand name.

## Phase 5: Listener (2026-11-27)

### Done
- `backend/schemas.py`: `FarmerRequest` (transcript, language, wants_water, wants_leaf, wants_spray, crop, summary_en,
  plus days_since_water, source, warnings, error).
- `backend/gemini.py`: `audio_part()` (wav bytes as a Gemini part). `backend/config.py`: `FFMPEG` (env `FFMPEG_PATH`),
  `FFMPEG_TIMEOUT_S` 20, `AUDIO_MAX_S` 60.
- `backend/tools/listen.py` `understand(audio_path, text, crop_hint, has_leaf_photo, has_bottle_photo)`:
  ffmpeg -> 16 kHz mono 16-bit wav (any format ffmpeg reads; temp folder, deleted after) -> one Gemini call with the
  audio and a JSON schema. Typed text (Urdu script or Roman Urdu) goes to Gemini as text. Plain code then decides:
  leaf photo -> wants_leaf, bottle photo -> wants_spray; crop picked on screen wins (heard crop only warns);
  days_since_water kept only if 0-60; speech is never "roman_urdu" (-> urdu); nothing asked -> daily water check.
  If Gemini writes the transcript in Devanagari, one extra text-only call rewrites it in Urdu script.
- Fallbacks (flagged "FALLBACK" in warnings, never raises): broken/missing audio or ffmpeg failure or Gemini failure
  -> typed text via Gemini -> keyword rules (Urdu + Roman Urdu + Punjabi words) -> photos only. No audio and no text
  -> intent from the photos, no Gemini call.
- `tests/test_listen.py`: 35 tests, fake Gemini; ffmpeg really converts generated m4a/webm/ogg/mp3 tones.
  `pytest`: 155 passed.
- `backend/scripts/smoke_listen.py [audio ...]` (default: the 3 voice notes; crop hint from file name, no photos).

### Smoke (gemini-3.5-flash-lite; files/smoke_listen_run1.txt, _run2.txt; 5 Gemini calls in total)
| note | transcript (Gemini) | lang | water | leaf | spray | crop |
|---|---|---|---|---|---|---|
| 01 water wheat | السلام علیکم! میری گندم کی فصل میں ابھی شاخیں نکل رہی ہیں۔ کیا میں آج پانی لگاؤں یا انتظار کروں؟ | urdu | yes | - | - | wheat |
| 02 disease wheat | میرے گندم کے پتوں پر پیلے رنگ کی دھاریاں بن گئی ہیں۔ میں پتے کی تصویر بھیج رہا ہوں، بتائیں کون سی بیماری ہے؟ | urdu | - | yes | - | wheat |
| 03 spray rice | میرے دھان کے پتوں پے بھورے دھبے ہیں میرے پاس سپرے کی ایک بوتل ہے کیا یہ ٹھیک ہے اور سپرے کب کروں | urdu | - | yes | yes | rice |
- All 3 intents match the scripts in data/samples/manifest.csv.
- Run 1: note 03 came back in Devanagari with language "roman_urdu" -> fix added; run 2 (note 03 only) rewrote it in
  Urdu script (2 calls). The rewrite said "ایک بوتل" (a bottle) where the Hindi text had "ये बोतल" (this bottle).

### Known limits
- Only Urdu voice notes tested; no real Punjabi or Roman-Urdu-typed sample yet (covered by mocked tests only).
- Note 03 needs 2 Gemini calls (Devanagari rewrite); the rewrite can change a small word.
- days_since_water is only filled if the farmer says it; none of the 3 notes say it.
- Keyword fallback is substring matching: rough, flagged as FALLBACK.

## Phase 6: Reply + Urdu voice (2026-11-27)

### Done
- `backend/schemas.py`: `Reply { urdu, english, source: gemini|gemini_retry|template, problems, warnings, error }`,
  `VoiceResult { path, voice, warnings, error }`.
- `backend/tools/reply.py`:
  - `prepare_facts(facts)`: plain code turns request/water/leaf/bottle/spray into a small facts dict and decides what
    must be said as fixed Urdu + English "points" (leaf+bottle in one sentence, water in one, officer line). Dates and
    the spray time become Urdu words in code (آج / کل / پرسوں / weekday, صبح 8 بجے), so Gemini does no date maths.
  - `write_reply(facts)`: Gemini (one call) rewrites the points as <= 3 short Urdu sentences + English, only from the
    facts. `check_reply()` (plain Python) rejects: a chemical amount (number in ASCII/Urdu/Arabic digits or a number
    word, then ml/gram/litre/kg/spoon/packet/sachet/cc/... in English, Roman Urdu or Urdu; bottle/bag/بوتل only after
    digits, so "ایک بوتل" = "a bottle" passes; ملی میٹر and کلو میٹر are not doses); > 3 sentences; non-Urdu script;
    no "follow the label" + "agriculture officer" (لیبل, زرعی افسر) when a spray is involved; no "یقین نہیں" / "not
    sure" when the leaf verdict is not_sure; no "نہ کریں" / "do not" when the bottle is the wrong type.
    Rejected -> regenerated once with the problems listed; rejected again or Gemini down -> template (the points),
    flagged FALLBACK. Bad facts -> generic apology, never raises.
- `backend/tools/voice.py` `speak(urdu, run_id)` -> `files/<run_id>/reply.mp3` (edge-tts ur-PK-UzmaNeural, then
  ur-PK-AsadNeural as retry/fallback, 20 s each, flagged). `speak_detail` also returns the voice used. run_id must be
  letters/digits/_/-. Works from inside a running event loop (thread).
- `tests/test_reply.py`: 68 tests (dose finder: 29 doses caught, 13 harmless numbers passed; every check rule;
  templates pass the check in 7 scenarios; regenerate-once and template paths with a fake Gemini; voice fallback with
  a fake edge-tts). `pytest`: 223 passed.
- `backend/scripts/smoke_reply.py [scenario ...]`: 4 scenarios with SAMPLE inputs run through the real
  water_and_spray / decide_leaf / check_spray, then real Gemini + real edge-tts.

### Smoke (gemini-3.5-flash-lite + edge-tts Uzma; files/smoke_reply_run1.txt, _run2.txt; 5 Gemini calls)
All passed the safety check on the first Gemini answer (no regenerations, no fallbacks). mp3s in
files/smoke_reply_1..4/reply.mp3 (58-114 kB).
1. wrong spray + rain: آپ کی گندم کے پتے پر پیلی کنگی ہے جس کے لیے پھپھوندی مار دوا (فنگسائیڈ) چاہیے، لیکن یہ کیڑے مار دوا ہے اس لیے سپرے نہ کریں۔ کل سے بارش متوقع ہے لہذا پانی نہ لگائیں اور بارش کا انتظار کریں۔ لیبل کی ہدایات پر عمل کریں اور اپنے زرعی افسر سے تصدیق کریں۔
2. healthy + dry: آپ کی گندم کا پتا صحت مند لگ رہا ہے، ابھی کسی سپرے کی ضرورت نہیں۔ بارش کی امید کم ہے، اگلے دو دن میں فصل کو پانی لگائیں۔
3. not_sure (run 2, after the label rule was added): مجھے یقین نہیں کہ دھان کے پتے پر کون سی بیماری ہے، شاید یہ بھورے دھبوں کی بیماری ہو۔ کوئی بھی سپرے کرنے سے پہلے اپنے زرعی افسر سے مشورہ کریں اور لیبل پر لکھی ہدایات پر عمل کریں۔
4. retake: پتے کی تصویر صاف نہیں آئی، دن کی روشنی میں ایک پتے کی قریب سے نئی تصویر بھیجیں۔ کوئی بھی سپرے کرنے سے پہلے اپنے زرعی افسر سے مشورہ کریں اور تب تک کوئی سپرے نہ کریں۔
- Run 1 scenario 3 dropped "follow the label" (only the officer). The check now also requires لیبل / "label" when a
  spray is involved; run 2 kept it.

### Known limits
- **Urdu NOT yet reviewed by a native speaker** (user is arranging it). Words to check: crop/disease/product names
  (گندم، دھان، پیلی کنگی، بھوری کنگی، بھورے دھبوں کی بیماری، بلاسٹ کی بیماری، پھپھوندی مار دوا) and the template sentences.
- The rice standing-water note is in the facts but not said (3-sentence limit).
- The retake reply in run 1 said the officer line even though no spray was asked (spray check gave ask_officer for
  not_a_leaf). Phase 8 can skip the spray check on retake if that sounds odd.
- The dose check is pattern-based; a dose written fully in words with an unusual unit could slip past (Gemini is also
  told never to give amounts).

## Phase 7: MCP servers inside ADK (2026-11-27)

### Done
- `backend/config.py`: `NPX`, MCP server args, `FARM_RECORDS_DIR` (env, empty = `./farm_records`), `FARM_LOG_NAME`
  `log.md`, real tool names, `MCP_START_TIMEOUT_S` 60, `MCP_CALL_TIMEOUT_S` 20. `.env.example`: `FARM_RECORDS_DIR=`.
- `backend/agent/mcp.py`:
  - `weather_toolset()`: ADK `McpToolset` + `StdioConnectionParams` (npx open-meteo-mcp-server), `tool_filter=["weather_forecast"]`.
  - `files_toolset()`: ADK `McpToolset` (npx @modelcontextprotocol/server-filesystem <FARM_RECORDS_DIR>),
    `tool_filter=[write_file, append_file, read_text_file, list_directory]`. The server may only touch that folder.
  - `forecast_args()`: same fields/units as the REST backup (km/h, mm, Asia/Karachi, 7 days), as lists.
  - Direct calls without Gemini: `get_forecast_mcp(lat, lon)` -> `weather.normalise(source="open-meteo-mcp")`; MCP
    failure -> direct Open-Meteo REST (then saved sample), flagged "FALLBACK". `append_log_mcp(line)` -> MCP
    `append_file`; failure -> plain Python append, flagged. Both return a step `{agent, tool, via, status, detail_en, ms}`.
  - 20 s per call; reads retried once; a write is retried only if the server never started (no double log lines).
  - `compact_forecast_summary()`: short summary for Gemini (the code keeps the full 168-hour forecast).
- npx now runs with `--prefer-offline`: server start ~29 s -> ~2 s on this PC (it otherwise asks the npm registry each time).
- `backend/scripts/smoke_mcp.py [--no-agent]`: part A direct (no Gemini), part B tiny ADK `LlmAgent` "mcp_test_agent"
  with both toolsets, `InMemoryRunner`, every event printed, Gemini calls counted.
- `tests/test_mcp.py`: 18 tests (fake toolsets: retry, fallbacks, no write retry, error results; 2 live tests start
  the real servers: MCP forecast -> normalise -> water_and_spray, and two appends in a temp folder). `pytest`: 241 passed.

### Smoke (2026-11-27 03:40 PKT; files/smoke_mcp_run1.txt)
- Part A: weather_forecast via MCP ok (7 days, 168 hours, 2.4 s); append_file via MCP ok (1.8 s).
- Part B, gemini-3.5-flash-lite, **3 Gemini calls**, 5 events, 6.0 s:
  1. function_call weather_forecast(Chiniot args) 2. function_response (summary: 7 days, 168 hours, 0 mm rain)
  3. function_call append_file(farm_records/log.md, test line) 4. function_response "Successfully appended"
  5. final text. Both MCP tools called by the agent.
- MCP forecast -> normalise -> water_and_spray (same numbers as the Phase 3 REST run):
  wheat tillering no_water_needed (crop use 10.0 mm, rain 0 mm); rice tillering no_water_needed (14.7 mm);
  spray window Fri 27 Nov 06:00 for both.

### Known limits
- The Open-Meteo MCP server rounds latitude/longitude to 1 decimal (31.7, 73.0); the returned grid point is the same
  as the REST call (31.74, 72.93).
- `farm_records/log.md` now holds 3 TEST lines from the smoke runs (folder is git-ignored); clear it before the demo.
- `tool_context=None` for direct MCP calls works with google-adk 2.15.1 but is not a documented API; the agent path
  (Phase 8) uses the normal ADK tool context.
- First ever npx start (empty cache, e.g. a new machine) still downloads the packages; Cloud Run must pre-install them.

## Phase 8: Boss agent + fallback pipeline (2026-11-27)

### Done
- `backend/schemas.py`: `Step {agent, tool, via, status, detail_en, ms, by: adk|pipeline|app}`, `RunInputs`,
  `AnalyzeResponse` (+ `log_written`, `report_path`, `gemini_calls`). `backend/gemini.py`: `call_count` (every request).
- `backend/agent/store.py`: in-memory run store by run_id (uploads, results, steps, warnings);
  `RunState.missing_steps()` = the required-step check (plain code).
- `backend/agent/steps.py`: the work behind every tool, shared by agent and pipeline (`do_understand`, `do_water`,
  `do_leaf`, `do_bottle`, `do_spray`, `do_reply`, plus direct MCP `do_forecast_direct`, `do_log_direct`,
  `do_report_direct`). Gemini only gets small summaries; blocking work runs in threads (parallel tool calls work).
- `backend/tools/records.py`: `log_line()` and `report_text()` (no doses).
- `backend/agent/agent.py`: ADK `LlmAgent` "zarkhez_advisor" (GEMINI_MODEL, temperature 0) with the Open-Meteo MCP
  and file-system MCP toolsets + 6 Python tools. Plan in the instruction, in the user's order: understand ->
  (weather MCP only for water/spray, leaf/bottle only if photos) -> water rule + spray match -> log via MCP
  (+ report only if approved) -> write_urdu_reply last.
  Plain-code guards (before_tool_callback): log/report text and paths always come from code; report blocked unless
  approved; log only once and only after all checks; check_spray_match blocked when there is no bottle and no
  spray question (added after smoke run 2, unit-tested, not yet re-run live).
  after_tool_callback keeps the full MCP forecast in code and gives Gemini a forecast_id.
- `backend/agent/runner.py`: `analyze(inputs)`: ADK Runner + InMemorySessionService; steps from events (a "plan"
  step per model turn naming the tools Gemini chose, one step per tool result, a "finish" step).
  Agent error / 60 s timeout / skipped required step -> `pipeline.run_pipeline(only_missing=True)`, mode
  "pipeline", FALLBACK warning naming the reason and the steps the pipeline ran.
- `backend/pipeline.py`: same steps in fixed order with direct calls; keeps what the agent already did.
- `tests/test_agent.py`: 19 tests (fakes only; one drives the real ADK Runner with a scripted fake LLM).
  `pytest`: 260 passed.
- `backend/scripts/smoke_agent.py [--pause 60] [1 2 3 4]`. New sample: `data/samples/blurry/wheat_blurry_SYNTHETIC_01.jpg`
  (blurred John Innes yellow-rust photo, in manifest.csv as synthetic).

### Smoke (gemini-3.5-flash-lite; files/smoke_agent_run1.txt, _run2.txt)
- Run 1 (no pause, 30 Gemini calls): free-tier 429 RESOURCE_EXHAUSTED hit scenarios 2 and 3 mid-run; the runner
  fell back to the pipeline both times (mode=pipeline, flagged) and still returned a reply and wrote the log.
  Scenario 1 reply fell back to the template (Gemini broke a safety rule twice; problems not printed in run 1).
- Run 2 (`--pause 60`, **34 Gemini calls**: 9 + 9 + 7 + 9, of which 23 advisor turns, 11 tool calls): all 4 mode=adk,
  no fallback, 16-27 s each. Tools chosen by the agent:
  | scenario | understand | weather MCP | water rule | leaf | bottle | spray match | log MCP | reply |
  |---|---|---|---|---|---|---|---|---|
  | wheat wrong spray | yes | yes | yes | yes | yes | yes | yes | yes |
  | rice healthy dry | yes | yes | yes | yes | - | - | yes | yes |
  | water voice note | yes | yes | yes | - | - | - | yes | yes |
  | blurry photo | yes | - | - | yes | - | yes (should not have; now blocked) | yes | yes |
  Results: 1 wrong_type (insecticide for yellow rust), "do not spray"; 2 rice healthy, no_water_needed;
  3 voice understood, no_water_needed; 4 retake.

### Known limits
- Free-tier Gemini per-minute limit: ~9 calls per request; back-to-back requests hit 429 (fallback works, but the
  listener/reply then use keywords/templates). Vertex AI with credits (Phase 10) should remove this.
- Real forecast had 0 mm rain all week, so the "wait for rain" path was not seen live (covered by Phase 3 tests).
- Advisor log line is written before the reply (user's order: reply last), so log.md has decisions, not reply text.
- Gemini's Urdu named the bottle as "سپراکی سائیڈ مالاتھیان" (odd transliteration) and added a greeting in
  scenario 3: needs the native-speaker review.
- After a timeout, a tool thread that is still running may finish later; the pipeline may redo that step.
- farm_records/log.md now holds 8 smoke lines (run ids smoke_agent_*); clear before the demo.

## Phase 9: FastAPI API + records (2026-11-27)

### Done
- `backend/main.py` (FastAPI, run: `.venv\Scripts\python -m uvicorn backend.main:app --port 8000`):
  - CORS for http://localhost:5173 and http://127.0.0.1:5173 (+ optional `EXTRA_CORS_ORIGINS`).
  - `GET /api/health`: model name, key set yes/no (never the key), farm_records and model folder present. No Gemini call.
  - `POST /api/analyze` (multipart): files `audio`, `leaf`, `bottle` (all optional); form `text`, `lat`, `lon`, `crop`,
    `stage`, `place`. Checks crop (wheat/rice), stage (must be a stage of that crop, or empty), lat/lon range, at
    least one of voice/text/photo. Missing lat/lon -> Chiniot, flagged "DEFAULT" in warnings. Uploads saved as
    `files/<run_id>/upload_<field><ext>`; 8 MB per file (413), whole body over 25 MB refused before reading;
    leaf/bottle must be image/* (or octet-stream) AND JPEG/PNG/WEBP magic bytes (415); audio must be webm/ogg/wav/
    m4a/mp3/flac magic bytes. Empty file parts count as "not sent". Runs `runner.analyze` (agent, pipeline for
    whatever it missed); if the runner itself raises, the plain pipeline runs and a FALLBACK warning says so.
    The request time is fixed at the start (inputs.now). Response + inputs saved as `files/<run_id>/run.json`.
  - `POST /api/report/{run_id}`: rebuilds the run from run.json, writes `farm_records/report_<run_id>.md` with the
    file-system MCP `write_file` (plain write as flagged backup), returns `{run_id, report_path, steps[], warnings}`
    and saves the report path + step into run.json. This is a direct MCP call by the app (step by="app"), not a new
    agent run: calling this endpoint IS the farmer's "yes", and it saves ~9 Gemini calls.
  - `GET|HEAD /files/{run_id}/{name}`: only .mp3/.jpg/.jpeg/.png/.webp, plain names, resolved path must sit directly
    in files/<run_id>/ (run.json and anything else -> 404).
  - `GET /api/demo` (list) and `GET /api/demo/{name}` (`[a-z0-9_]{1,40}`, from backend/demo/<name>.json).
  - Every error is `{"error": {code, message_en, message_ur, field?}}`; 404/405/422/500 too; no stack traces.
  - Disease model preloaded at startup (`PRELOAD_MODEL=false` skips). Serves web/dist at "/" if it exists.
- `backend/tools/records.py`: log line and report now have date, location (lat/lon + nearest known town within
  15 km, or the place given), crop, stage, lesion %, leaf verdict, bottle name/type (+ active ingredient name in the
  report), water advice, spray window, and "Please confirm with your agriculture officer." Free text (farmer's words,
  bottle name, reply) goes through `strip_doses()` (the reply dose finder) -> "[amount removed]". Already used by
  the agent guard and pipeline (`steps._record_args` now passes lat/lon).
- Tests: `tests/test_records.py` (11), `tests/test_api.py` (40, TestClient, fake runner + fake MCP, no network:
  CORS, uploads, magic bytes, 8 MB, body limit, bad fields, friendly 404/405/500, agent crash -> pipeline, report
  via MCP + MCP failure fallback, 9 path-traversal URLs, demo names). **`pytest`: 311 passed.**

### Real curl runs (2026-11-27 07:55-08:02 PKT; `phase9_curl_outputs.txt` in the project root)
| demo | mode | Gemini calls | time | result |
|---|---|---|---|---|
| wheat_wrong_spray | adk | 9 | 25.7 s | yellow rust confident (45.7 % damage), insecticide -> wrong_type, "do not spray" |
| rice_healthy_dry | adk | 9 | 13.2 s | rice healthy, no_water_needed, spray not_needed |
| water_voice (run 1) | adk | 7 | 16.8 s | understood, no_water_needed; edge-tts NoAudioReceived for both voices -> text only, flagged |
| water_voice (run 2, saved) | adk | 8 | 32.6 s | same answer, mp3 made |
| blurry_photo | adk | 8 | 17.5 s | retake; agent tried check_spray_match, blocked by the app rule |
- Saved to `backend/demo/{wheat_wrong_spray,rice_healthy_dry,water_voice,blurry_photo}.json`.
- Health 200; text file as leaf -> 415 not_an_image; 9 MB photo -> 413 file_too_large (both with Urdu message);
  `POST /api/report/6308e652c46d` -> 200, written via MCP (1.2 s); mp3 + marked image served (HEAD/GET 200);
  `..%2f..%2f.env` and run.json -> 404. No API key in any output, demo JSON or farm record (checked against .env).
- `phase9_farm_records.txt` (project root) holds log.md and the report.

### Known limits
- The report for run 6308e652c46d shows the report time (08:00), not the request time (07:56): fixed afterwards
  (inputs.now set at /api/analyze, unit-tested), not re-run live.
- Spray window "2026-11-27T07:00" was given at 07:56: the Phase 3 rule counts the current hour. Phase 3 item, not changed.
- Rice demo: the listener read "پانی لگاؤں یا نہیں" as leaf+spray, not water (water advice still came, because
  the spray question needs weather). Listener prompt issue (Phase 5), not changed.
- edge-tts failed once (service glitch; same text worked a minute later). The fallback flag worked.
- Runs and uploads live in files/ (temporary); on Cloud Run run.json must move to the records bucket (Phase 10).
- In-memory RunState is per process; report works across restarts through run.json.
- farm_records/log.md still has the Phase 7-8 TEST/smoke lines; clear before the demo.
- Demo JSON audio/image URLs point at files/<run_id>/, which are not committed (git-ignored).

## Phase 11: Frontend, functional (2026-11-27)

### Done
- `web/` (Vite 7 + React 19 + recharts 3), one screen:
  - Header: crop (wheat/rice), stage (same ids as config.KC), place (My farm 31.6011, 73.0358 default; Chiniot; Faisalabad). Remembered in localStorage.
  - ChatPanel: hold-to-record voice (MediaRecorder; webm on Android/Chrome, mp4/m4a on iPhone; 60 s max; too-short clips refused),
    leaf + bottle photo inputs (`capture="environment"`; photos over 2.5 MB or not JPEG/PNG/WEBP are re-encoded to JPEG, max 2048 px),
    text box, "use my location" (GPS; on refusal/no https it falls back to the chosen place with a notice), Send.
  - VerdictCard (Urdu + English reply, reply.mp3 autoplay with a "play" button if the phone blocks autoplay, water decision, warnings, ADK vs pipeline),
    WeatherChart (rain bars, crop water line, max wind under each day, red if >= 15 km/h; lazy-loaded), LeafCard (marked image, damage %, verdict),
    SprayCard (verdict, bottle, needed type, safe spray time, officer line), StepsCard (every step, MCP steps get a purple 'MCP' badge),
    ReportCard ("Report bana doon?" Haan -> POST /api/report/{run_id}; Nahi -> no report).
  - While waiting: the usual steps light up one by one, labelled "the steps it usually takes"; the real log replaces them.
  - Errors: the API's message_ur + message_en; network/timeout/HTTP errors get our own Urdu + English text.
  - Relative URLs only (/api, /files). Saved sample runs (/api/demo) selectable in the footer, clearly labelled "recorded earlier, not live".
- `npm run dev` (proxy to 127.0.0.1:8000), `npm run dev:lan` (HTTPS self-signed on the LAN, needed for mic + GPS on phones), `npm run build` -> web/dist,
  which backend/main.py already serves at "/".

### Tested (cloud container, headless Chromium)
- Build OK. Screens at 360, 390 and 1280 px: no horizontal scroll, no console errors.
- Flow tested against a STUB server that replays the saved real run backend/demo/wheat_wrong_spray.json (not a live agent run):
  text + leaf + bottle -> waiting steps -> all cards -> report Haan.
- NOT yet tested: live /api/analyze through the UI, real microphone recording, phone over the LAN, Cloud Run (deploys on hold).

### Known limits
- Dockerfile does not build web/ yet (add a node build stage when deploys resume).
- No Urdu web font loaded (phones use their own Noto font); design is Phase 12.

## Phase 12: Visual design (2026-11-27)

### Done
- Look based on the MotionSites "Acreage Farming" design (premium, so not imported: rebuilt by hand from its preview, no paid files).
  Near-black dusk background with deep olive greens, wheat-gold accent (primary buttons, crop selector, chart line), dark glass cards
  with hairline borders, larger radii and padding, Instrument Serif italic for card titles and numbers.
- Fonts are self-hosted (npm @fontsource, no Google Fonts call): Noto Nastaliq Urdu for all Urdu (`.ur`, right to left, line-height 2),
  Instrument Serif italic (22 KB) for accents, the phone's own sans font for English. The Nastaliq file is preloaded from index.html
  (small Vite plugin in vite.config.js).
- New `Hero.jsx` above the app: name, one-line pitch (English + Urdu), "Try it" button that scrolls to the app (and moves focus there),
  three facts (3 checks, 7-day weather, Urdu voice). Pure CSS/SVG background, no video and no images, so it stays fast on phones.
- One motion: result cards rise into place when an answer arrives (0.5 s, small stagger). `prefers-reduced-motion: reduce` turns off all
  animation (rise, mic pulse, spinner) and smooth scrolling.
- Header is sticky only at >= 760 px (on phones it covered a third of the screen).
- No logic, API or component behaviour changed; all class names kept.

### Tested (cloud container, headless Chromium, STUB server replaying backend/demo/*.json, not live Gemini)
- Pixel 7 emulation and 1280 px: text + leaf + bottle photo -> waiting steps -> all 7 cards -> report "Haan" -> report saved;
  saved-sample picker; no horizontal scroll; no console errors. Urdu computed font = Noto Nastaliq Urdu, direction rtl.
- Reduced motion: cards have animation none. "Try it" lands the app at the top of the screen.
- Lighthouse mobile (simulated slow 4G), performance / accessibility / best practices:
  - before 96/100/100 (no gzip), 100/100/100 (gzip)
  - after  86/100/100 (no gzip), 96/100/100 (gzip)
  The drop is the 160 KB Nastaliq font, which phones now download (before, Urdu used whatever font the phone had).
- NOT tested: a real phone over the LAN, live /api/analyze, real microphone.

### Open
- FastAPI does not gzip responses. Adding `app.add_middleware(GZipMiddleware, minimum_size=1000)` in backend/main.py would lift
  mobile performance from about 86 to about 96 (the 256 KB app bundle becomes 81 KB).
- After copying: run `npm install` in web/ (new font packages), then `npm run build`.
- Language switch (added after review): English is the default. A switch (English | اردو) sits in the hero and in the header
  (`LangSwitch.jsx`), and the choice is remembered on the phone (localStorage `zk.lang`). English mode hides the Urdu text with CSS
  (`html[data-lang="en"] .ur`). Urdu mode shows Urdu (Nastaliq) first, with English as small help text. The voice reply stays in Urdu.
  Tested with Pixel 7 emulation: default en, switch, reload remembers, full flow still passes with no errors.
