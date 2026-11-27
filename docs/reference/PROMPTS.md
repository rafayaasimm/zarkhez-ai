# Zarkhez AI: Claude Code Prompts (run in order)

How to use:
- Put `CLAUDE.md` in the repo root. Claude Code reads it automatically.
- Paste **one prompt at a time**. Do not paste the next one until the current module's "Done when" is met and you have checked the output yourself.
- If something fails, say: *"Fix only this, re-run the tests and the smoke script, and show me the real output."*
- After each phase, commit: `git add -A && git commit -m "Phase N: <module>"` (check that no key is in the diff).

---

## Before you start (you, not Claude Code)

1. Gemini API key from https://aistudio.google.com/apikey
2. Google Cloud project with your credits; install the gcloud CLI and run `gcloud auth login` and `gcloud config set project <PROJECT_ID>`.
3. Install Python 3.11, Node.js 20, ffmpeg, Git.
4. Create an empty GitHub repo `zarkhez-ai` and clone it.
5. Put `CLAUDE.md` and `PROMPTS.md` in the repo root, and the prototype `index.html` in `docs/reference/`.
6. Collect your own photos: 5+ wheat leaves, 5+ rice leaves (healthy and sick if possible), 3 spray bottles (one fungicide, one insecticide), and record 3 short Urdu voice notes. Put them in `data/samples/`.

---

## Phase 0: Setup and environment check

```
Read CLAUDE.md fully. Phase 0 only.
1. Create the folder structure from section 4, .gitignore, .env.example (names only), requirements.txt (CPU torch), and an empty PROGRESS.md.
2. Create a Python 3.11 virtual environment and install requirements.
3. Write backend/scripts/check_env.py that checks and prints PASS/FAIL for each:
   - Python version, ffmpeg on PATH, node and npx versions
   - GOOGLE_API_KEY present (do not print it); list available Gemini models and confirm GEMINI_MODEL works with a one-line test call
   - Download wambugu71/crop_leaf_diseases_vit and print its id2label list exactly
   - Start the Open-Meteo MCP server and the file-system MCP server (pointed at ./farm_records) with the MCP Python client, list their tools with parameters, then stop them
   - One direct Open-Meteo REST call for Chiniot (31.72, 72.98)
4. Run it and show me the full output. Record the real model labels and MCP tool names in PROGRESS.md.
Do not write any other module.
```

**Done when:** every line says PASS, and you have the real model labels and MCP tool names.

---

## Phase 1: Disease model and evaluation (most important)

```
Read CLAUDE.md sections 5.1 and 7. Phase 1 only.
1. backend/tools/disease.py: load the model once (use its own image processor for preprocessing). predict(image_path, crop_hint) returns DiseasePrediction exactly as in section 5.1:
   - full softmax over all labels, top-3
   - crop_of_top parsed from the label; category mapping: rust/spot/blast/blight -> fungal_disease, healthy -> healthy, Invalid -> not_a_leaf, corn/potato -> other_crop
   - in_crop_label/in_crop_score: renormalise scores over only the farmer's crop classes
   - optional test-time augmentation (original + horizontal flip, averaged), behind a flag
2. data/eval/manifest.csv format: path,crop,true_label,source_url,licence. Write backend/scripts/eval_disease.py as in section 7 (accuracy, per-class precision/recall, confusion matrix, crop-confusion rate, accuracy and coverage at thresholds 0.4..0.9, separate results for 'internet' and 'own' photos). It writes data/eval/report.md.
3. Tell me exactly which images to collect (classes and counts), and help me find public sources with clear licences. Do NOT download copyrighted images without a licence. Wait for me to add the images.
4. When images are in place: run the eval with and without TTA and crop-restriction, and show a comparison table. Recommend the threshold and settings with the numbers. Save them in config.py.
5. tests/test_disease.py: label mapping, crop restriction maths, a real prediction on one sample image.
Stop and show me the eval report.
```

**Done when:** `report.md` exists, you understand the per-class numbers, and the threshold is chosen from data. If one class is weak (for example rice blast), note it. Gemini's double-check in Phase 2 covers it, and you say so honestly in Q&A.

---

## Phase 2: Leaf check (OpenCV + Gemini double-check + decision)

```
Read CLAUDE.md sections 5.2-5.4 and 6 (leaf decision). Phase 2 only.
1. backend/gemini.py: one client from env; ask_json(parts, schema_model) using response_mime_type='application/json' and response_schema; 20 s timeout, one retry, returns None on failure.
2. backend/tools/leaf.py:
   - measure(image_path, run_id): resize to 600 px wide, HSV; ignore background (S < 0.22 or V < 0.18); green hue 35-85, yellow/brown hue 7-34 (OpenCV 0-180 scale); lesion_pct; save files/<run_id>/leaf_marked.jpg with yellow/brown painted red.
   - gemini_check(image_path, crop_hint, candidate_labels): Gemini picks ONE of the candidate labels (the farmer's crop classes + 'none') as multiple choice, plus is_leaf, photo_ok, crop_seen, looks_sick, confidence, retake_hint_en. Prompt: cautious plant doctor for wheat and rice in Punjab, Pakistan; describe only what is visible; never give doses.
   - decide_leaf(pred, check, crop_hint) exactly per section 6.
3. Run the whole leaf check over data/eval and add Gemini-alone accuracy and combined-decision results (confident accuracy, not_sure rate) to data/eval/report.md.
4. tests/test_leaf.py: every decision branch with fake inputs; measure() on a synthetic image with a known yellow area.
Stop and show me: tests, the combined table, and 3 marked images.
```

**Done when:** "confident" answers are highly accurate on the eval set, and wrong cases mostly land in "not_sure" rather than being stated confidently.

---

## Phase 3: Weather and water

```
Read CLAUDE.md sections 5.5 and 6 (water, spray window). Phase 3 only.
1. backend/tools/weather.py:
   - get_forecast_direct(lat, lon): Open-Meteo REST, timezone Asia/Karachi, forecast_days 7, daily precipitation_sum, precipitation_probability_max, et0_fao_evapotranspiration, wind_speed_10m_max, temperature_2m_max; hourly precipitation, precipitation_probability, wind_speed_10m. Save a sample response to data/samples/forecast_chiniot.json for offline fallback.
   - normalise(forecast_json) -> one internal Forecast shape (so MCP and direct responses both work later).
   - water_and_spray(forecast, crop, stage) per section 6, Kc values in config.py for wheat and rice stages.
2. tests/test_weather.py: rain coming -> wait; dry hot week -> water; windy -> no spray window; rice vs wheat Kc; normalise() on the saved sample.
3. Smoke: run for Chiniot and Faisalabad, wheat tillering and rice tillering, and print the decisions.
Stop and show me.
```

---

## Phase 4: Bottle and spray rules

```
Read CLAUDE.md sections 5.6-5.7 and 6 (spray rules, safety). Phase 4 only.
1. backend/tools/bottle.py read_bottle(image_path) with Gemini: copy product name and active ingredient exactly as printed; classify type; label_readable=false if unreadable; never invent text.
2. backend/tools/spray_rules.json and backend/tools/spray.py check_spray(category, product_type) per section 6.
3. tests/test_spray.py: every verdict. Smoke: read the 3 bottle photos in data/samples and print results.
Stop and show me.
```

---

## Phase 5: Listener (voice)

```
Read CLAUDE.md section 5.8. Phase 5 only.
backend/tools/listen.py understand(audio_path, text, crop_hint): convert any audio (webm/ogg/m4a/mp3) to 16 kHz mono wav with ffmpeg, send to Gemini as audio with a schema; handle Urdu, Punjabi and Roman Urdu; if no audio/text, infer wants_* from which photos exist.
tests/test_listen.py with a mocked Gemini; smoke test on the 3 real voice notes in data/samples, printing transcript and intent.
Stop and show me.
```

---

## Phase 6: Urdu reply and voice

```
Read CLAUDE.md sections 5.9-5.10 and 6 (safety). Phase 6 only.
1. backend/tools/reply.py write_reply(facts): Gemini writes at most 3 short, simple Urdu sentences (Urdu script) ONLY from the facts JSON, plus English. Always include the officer line when a spray is involved; say 'yaqeen nahi' (not sure) when the leaf verdict is not_sure. Then a plain-Python safety check rejects any number followed by ml/gram/litre/kg/tablespoon/packet etc. and regenerates once, else uses a template reply.
2. backend/tools/voice.py speak(urdu, run_id) with edge-tts (Uzma, fallback Asad) -> files/<run_id>/reply.mp3.
3. Tests for the safety check. Smoke: 4 scenarios (wrong spray + rain; healthy + dry; not_sure leaf; retake) -> print Urdu + English, save mp3s.
Stop. I will get a native speaker to check the Urdu before we continue.
```

---

## Phase 7: MCP servers inside ADK

```
Read CLAUDE.md sections 2, 3 (MCP) and 8. Phase 7 only.
1. backend/agent/mcp.py: build two McpToolset objects with StdioConnectionParams:
   - Open-Meteo MCP (npx -y -p open-meteo-mcp-server open-meteo-mcp-server), tool_filter to the forecast tool name found in Phase 0
   - File-system MCP (npx -y @modelcontextprotocol/server-filesystem <FARM_RECORDS_DIR from env>), tool_filter write_file, read_text_file/read_file, list_directory (use the real names from Phase 0)
2. A tiny test ADK agent that (a) gets the Chiniot forecast via MCP and (b) appends a line to farm_records/log.md via MCP. Print every event and show that both MCP tools were called.
3. Confirm the MCP forecast can be passed through weather.normalise() into water_and_spray().
Stop and show me the event log.
```

---

## Phase 8: The boss agent and the fallback pipeline

```
Read CLAUDE.md sections 2, 5, 6 and 8. Phase 8 only.
1. backend/agent/agent.py: ADK Agent 'zarkhez_advisor' (GEMINI_MODEL). Tools:
   - Open-Meteo MCP toolset and file-system MCP toolset from Phase 7
   - Python tools that read uploads by run_id: understand_request(run_id), decide_water_and_spray(run_id, forecast_json), check_leaf(run_id), check_bottle(run_id), check_spray_match(run_id), write_urdu_reply(run_id)
   Instruction: first understand the request; call the weather MCP tool only for water/spray questions; call leaf/bottle tools only if those photos exist; never decide maths yourself, always use the Python tools; always append one line to log.md via the file-system MCP; write a report only when told the farmer approved; finish by calling write_urdu_reply.
2. backend/agent/runner.py: run with InMemorySessionService, collect every tool call from events as steps {agent, tool, via, status, detail_en, ms}, build AnalyzeResponse.
3. backend/pipeline.py: the same steps in fixed order using direct calls (fallback).
4. If the agent errors, times out (60 s) or skips a required step, fall back to the pipeline and add a warning.
5. Smoke: 4 scenarios end to end (wheat wrong spray, rice healthy dry week, water-only voice question, blurry photo). Print steps for each and show that the agent chose DIFFERENT tools for different requests.
Stop and show me.
```

---

## Phase 9: API and records

```
Read CLAUDE.md sections 5.11-5.12. Phase 9 only.
backend/main.py: FastAPI with CORS for localhost:5173; GET /api/health; POST /api/analyze (multipart: audio, leaf, bottle optional; text, lat, lon, crop, stage); POST /api/report/{run_id}; GET /files/{run_id}/{name}; GET /api/demo/{name} (saved real runs from backend/demo/). 8 MB upload limit, image type check, friendly errors.
backend/tools/records.py builds the log line and the Markdown report (date, location, crop, stage, lesion %, verdict, bottle, water advice, spray window, officer line).
tests/test_api.py with httpx TestClient (mock Gemini). Then real curl tests for all 4 scenarios, saving each response to backend/demo/<name>.json.
Stop and show me the curl outputs and farm_records contents.
```

---

## Phase 10: First Cloud Run deploy (API only)

```
Read CLAUDE.md section 3 (Google Cloud). Phase 10 only. Show me every gcloud command before running it.
1. Dockerfile: python:3.11-slim + Node.js 20 + ffmpeg; install requirements (CPU torch); pre-download the HF model and pre-install both MCP npm packages at build time; run uvicorn on $PORT.
2. Enable APIs: run, artifactregistry, cloudbuild, secretmanager, storage. Create secret gemini-api-key. Create bucket <project>-zarkhez-records.
3. Deploy to Cloud Run in asia-south1: --memory 2Gi --cpu 2 --min-instances 1 --timeout 120, secret GOOGLE_API_KEY from Secret Manager, env GEMINI_MODEL, Cloud Storage volume mounted at /mnt/farm_records with FARM_RECORDS_DIR=/mnt/farm_records (check current gcloud docs for the exact volume flags and execution environment).
4. Test the live URL: /api/health and one /api/analyze with a sample photo. Check that log.md appears in the bucket.
Stop and show me the live URL and test results.
```

---

## Phase 11: Frontend (make it work first)

```
Read CLAUDE.md and docs/reference/index.html. Phase 11 only. Function first, design later.
In web/ (Vite + React): one screen with Header (crop: wheat/rice, stage, place), ChatPanel (hold-to-record voice with MediaRecorder, leaf photo and bottle photo inputs with capture=environment, text box, use-my-location with fallback to place), VerdictCard, WeatherChart (recharts: rain bars, crop water line, wind labels), LeafCard (marked image, %, verdict), SprayCard, StepsCard (show every step and mark MCP calls with an 'MCP' badge), ReportCard ('Report bana doon?' Haan/Nahi).
Call the API with relative URLs; play reply.mp3; animate steps while waiting; show friendly Urdu + English errors. Must work at 360 px wide.
FastAPI serves web/dist in production. Test locally on a phone over the LAN, then on Cloud Run.
Stop and show me screenshots at 390 px and 1280 px.
```

---

## Phase 12: Design with MotionSites

```
Phase 12 only. Use the MotionSites MCP to improve the look WITHOUT breaking any function.
1. Search MotionSites for designs that fit: agriculture, earthy greens and wheat gold, clean dashboard, mobile-first. Show me the options and wait for me to pick one.
2. Apply the chosen look: fonts, colours, spacing, card style, one tasteful motion (respect prefers-reduced-motion). Optionally add a short landing hero above the app (name, one-line pitch, 'Try it' button that scrolls to the app). Use a background video only if it stays fast on mobile.
3. Keep Urdu text in a Nastaliq font, right-to-left.
4. Re-run the full end-to-end test on a phone after the redesign. Check Lighthouse mobile performance.
Stop and show me before/after screenshots.
```

---

## Phase 13: Final deploy, demo hardening, README, video

```
Phase 13 only.
1. Redeploy to Cloud Run; test the live HTTPS link on two phones (mic permission, photo capture, audio playback).
2. Run the 4 demo scenarios 5 times each on the live link; fix anything flaky. Make sure 'Load saved run' (?demo=1) works if the network fails.
3. README: what it is, track, architecture diagram (Mermaid), the 5 agents, where MCP is used and which decisions trigger it, model evaluation numbers (internet vs own photos), what is live vs limited, local run steps, deploy steps, no secrets.
4. Security check: no keys in the repo history; .env.example only.
5. Write a 3-5 minute demo video script: problem (20 s) -> live task on phone (2 min, showing steps and MCP badges) -> how it works (60 s) -> results and limits (30 s).
Stop and give me the final checklist with every item ticked or flagged.
```
