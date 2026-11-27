# Zarkhez AI: Project Spec and Build Workflow

Read this whole file before every task. It is the single source of truth for this project.
If anything here is unclear or looks wrong, stop and ask before writing code.

---

## 1. What we are building

**Zarkhez AI** (zarkhez = "fertile" in Urdu) is a multi-agent AI assistant for small **wheat and rice** farmers around **Chiniot and Faisalabad, Pakistan**.

The farmer uses **one web screen** on his phone:
1. Holds a button and records an **Urdu / Punjabi / Roman-Urdu voice note** (or types).
2. Adds a **leaf photo** (normal RGB phone photo) and optionally a **spray-bottle photo**.
3. The app sends his **location**, **crop** (wheat or rice) and **crop stage**.

Zarkhez AI replies with **one short Urdu instruction** (text + mp3 voice note) covering:
- **Water or wait?** (rain forecast + crop water use)
- **What is wrong with the leaf?** (trained disease model + Gemini double-check)
- **Is this bottle the right type of spray?** (label reading + rule table)
- **When is it safe to spray?** (wind + rain in the next hours)

Then it does the **boring paperwork**: it appends a line to the **farm log** and, only if the farmer says yes, writes an **evidence report** for the agriculture officer.

### Event context (Google AI Agentathon 2026, FAST CFD)
- **Track: Automating Boring Stuff.** The agent takes over the farmer's daily weather checking, spray decisions, record keeping and report writing.
- **Must use Google AI as a meaningful part:** Gemini API + Google ADK.
- **Must use at least one MCP server as a working part of the agent.** We use two: Open-Meteo MCP and file-system MCP. The judges will ask *which agent decisions lead to MCP tool calls*. Make that visible in the step log.
- **Must not be a plain chatbot, fixed workflow or RAG.** It must show planning, tool choice, decisions, multi-step execution and handling failures.
- **Final submission:** GitHub repo (code + README), **live deployed link**, 3–5 minute demo video.
- **Never present mock-ups as working.** Clearly label anything incomplete or sample data.
- **Never expose API keys** in the repo or the demo.

---

## 2. The agent team (5 agents, built by us; the boss does not create agents)

| Agent | Role | Uses |
|---|---|---|
| **Advisor (boss)** | Reads the request, plans, decides which helpers to call and in what order, joins results, applies safety rules, writes the Urdu reply, asks before making a report | Google ADK `Agent` + Gemini |
| **Listener** | Understands the voice note/text: what does the farmer want (water / disease / spray), which crop | Gemini (audio in) |
| **Weather & water** | Gets the 7-day forecast for the farm, decides water vs wait, finds a safe spray window | **Open-Meteo MCP** + our FAO-56 code |
| **Leaf check** | Diagnoses the leaf and measures damage; says "not sure" when evidence disagrees | **Trained HF model** + OpenCV + Gemini |
| **Spray check** | Reads the bottle label, checks product type vs problem, blocks wrong sprays | Gemini (vision) + rule table |

The boss also calls the **file-system MCP** to write the farm log (always) and the report (only after approval).

**Golden rule: Gemini understands; plain code decides.**
- Gemini: transcribe/understand voice, look at photos, read labels, write the final Urdu sentence.
- Plain Python with unit tests: water maths, spray window, model-vs-Gemini agreement, bottle-vs-problem check, all safety rules.

---

## 3. Everything we use (tell the user if any item is missing)

### Google
| Item | Use | Notes |
|---|---|---|
| Gemini API (`google-genai`) | Voice understanding, photo double-check, label reading, Urdu reply | Key from https://aistudio.google.com/apikey as `GOOGLE_API_KEY`. Model from env `GEMINI_MODEL`, default `gemini-flash-latest`. Verify available IDs with `client.models.list()` before hard-coding anything. |
| Google ADK (`google-adk`) | The boss agent, tools, MCP connection (`McpToolset`) | Docs: https://adk.dev/get-started/python/ and https://adk.dev/tools-custom/mcp-tools/ |
| Google Cloud (we have credits) | Deployment on **Cloud Run**, secrets in **Secret Manager**, images in **Artifact Registry**, farm records in a **Cloud Storage bucket** mounted into Cloud Run | Region: `asia-south1` (closest to Pakistan) unless the user says otherwise. Optional later: Gemini through Vertex AI using credits (`GOOGLE_GENAI_USE_VERTEXAI=true`). |

### AI model
| Item | Use | Notes |
|---|---|---|
| `wambugu71/crop_leaf_diseases_vit` (Hugging Face) | Leaf disease classification | Already trained. **Fine-tuned by us** (user approved 2026-11-26) on 441 CC BY 4.0 wheat/rice photos with `backend/scripts/train_disease.py` (CPU, minutes); the fine-tuned copy `models/crop_leaf_diseases_vit_ft` is the default because it beat the original on held-out photos (see `data/eval/report.md`). Keep a fine-tune only if it beats the current model on photo sources it never saw. ViT-tiny fine-tuned, Apache 2.0, RGB input, ONNX weights also available. Classes include Wheat Brown Rust, Wheat Yellow Rust, Wheat Healthy, Rice Brown Spot, Rice Leaf Blast, Rice Healthy, an "Invalid" class, plus corn/potato classes. **Read the real label list from the model config (`id2label`); do not trust this list blindly.** https://huggingface.co/wambugu71/crop_leaf_diseases_vit |

### MCP servers
| Item | Use | Run command |
|---|---|---|
| Open-Meteo MCP server | Weather forecast for the farm (the agent's weather tool) | `npx -y -p open-meteo-mcp-server open-meteo-mcp-server` https://github.com/cmer81/open-meteo-mcp |
| File-system MCP server | Write the farm log and reports, limited to one folder | `npx -y @modelcontextprotocol/server-filesystem <ABS_PATH_TO_FARM_RECORDS>` https://github.com/modelcontextprotocol/servers |

### Other libraries and services
| Item | Use |
|---|---|
| Open-Meteo REST API (https://open-meteo.com) | Direct-call backup if the MCP server fails. Free, no key. |
| FastAPI + Uvicorn + python-multipart | Backend API |
| transformers + torch (CPU) (or onnxruntime) | Run the disease model |
| OpenCV (`opencv-python-headless`), numpy, Pillow | Leaf damage % and marked image |
| edge-tts | Urdu voice reply (`ur-PK-UzmaNeural`, fallback `ur-PK-AsadNeural`). Free, no key. |
| ffmpeg | Convert browser webm audio to 16 kHz mono wav before Gemini |
| pydantic, python-dotenv, httpx, pytest | Schemas, config, HTTP, tests |
| Node.js 20 + npx | Runs the two MCP servers |
| React + Vite + recharts | Frontend (built last) |
| **MotionSites** (MCP integrated in Claude Code) | Visual design of the frontend, used only in the final design phase |

### Reference material (user will place in `docs/`)
- `docs/reference/index.html`: the clickable prototype screen (layout and colours to follow).
- The pitch deck and 10-hour plan (for context only).

---

## 4. Folder structure

```
zarkhez/
  CLAUDE.md                 # this file
  PROGRESS.md               # Claude Code keeps this updated after every module
  .env                      # local secrets, NEVER committed
  .env.example              # names only, no values
  .gitignore                # .env, __pycache__, files/, farm_records/, .cache, node_modules, data/eval/images
  Dockerfile
  docs/reference/           # prototype + notes
  data/
    eval/                   # disease-model test set (images NOT committed; manifest CSV committed)
      manifest.csv          # path, crop, true_label, source_url, licence
    samples/                # demo photos and voice notes we are allowed to use
  backend/
    main.py                 # FastAPI app, routes, serves web/dist in production
    config.py               # settings from env
    schemas.py              # all Pydantic models
    gemini.py               # shared Gemini client + ask_json helper
    tools/
      disease.py            # HF model wrapper
      leaf.py               # OpenCV measure + Gemini check + decide_leaf
      weather.py            # direct Open-Meteo backup + water/spray maths
      bottle.py             # label reading
      spray_rules.json
      spray.py              # check_spray
      listen.py             # voice/text understanding
      reply.py              # Urdu reply writer
      voice.py              # edge-tts
      records.py            # log/report text builders
    agent/
      agent.py              # ADK boss agent + McpToolset
      runner.py             # run the agent, collect steps from events
    pipeline.py             # same steps in fixed order (fallback)
    scripts/
      eval_disease.py       # model evaluation on data/eval
      smoke_*.py            # one quick script per module
  tests/                    # pytest, one file per module
  farm_records/             # local folder for file-system MCP (Cloud Storage mount in production)
  files/                    # generated mp3 + marked images (temporary)
  web/                      # React app (last phases)
```

---

## 5. Module contracts (inputs → outputs)

All results are Pydantic models in `schemas.py`. Every module returns a safe fallback instead of crashing.

1. **disease.predict(image_path, crop_hint)** → `DiseasePrediction { top_label, top_score, top3, crop_of_top, category, in_crop_label, in_crop_score, raw_scores }`
   - `category`: fungal_disease | healthy | not_a_leaf | other_crop | unknown
   - `in_crop_label`: best label restricted to the farmer's crop (renormalised over that crop's classes)
2. **leaf.measure(image_path, run_id)** → `{ lesion_pct, marked_image_path }`
3. **leaf.gemini_check(image_path, crop_hint, candidate_labels)** → `LeafCheck { is_leaf, photo_ok, crop_seen, looks_sick, chosen_label (one of candidate_labels or 'none'), confidence, retake_hint_en }`
4. **leaf.decide_leaf(pred, check, crop_hint)** → `LeafResult { verdict: confident|not_sure|retake|healthy, label, category, model_score, lesion_pct, reason_en }`
5. **weather.water_and_spray(forecast, crop, stage)** → `WaterResult { decision: wait|water_within_2_days|no_water_needed, reason_en, crop_use_7d_mm, rain_7d_mm, days[], spray_window{start, ok, reason_en} }`
6. **bottle.read_bottle(image_path)** → `BottleInfo { product_name, active_ingredient, product_type: fungicide|insecticide|herbicide|fertilizer|unknown, label_readable }`
7. **spray.check_spray(category, product_type)** → `SprayResult { verdict: match|wrong_type|not_needed|need_bottle|ask_officer, reason_en }`
8. **listen.understand(audio_path|None, text|None, crop_hint)** → `FarmerRequest { transcript, language, wants_water, wants_leaf, wants_spray, crop, summary_en }`
9. **reply.write_reply(facts)** → `Reply { urdu, english }` (max 3 short sentences, Urdu script, simple words)
10. **voice.speak(urdu, run_id)** → mp3 path
11. **POST /api/analyze** → `AnalyzeResponse { run_id, request, water, leaf, bottle, spray, reply, audio_url, leaf_marked_url, steps[], mode: adk|pipeline, warnings[] }`
12. **POST /api/report/{run_id}** → `{ report_path, steps[] }` (the agent writes the report via file-system MCP)

---

## 6. Decision rules (plain Python, all unit-tested)

**Water** (wheat and rice, approximate FAO-56 crop coefficients; keep in `config.py` with a comment):
- Wheat Kc: sown 0.4, tillering 0.75, heading 1.15, ripening 0.4
- Rice Kc: transplanted 1.05, tillering 1.1, flowering 1.2, ripening 0.9
- `crop_use_7d = Σ Kc × ET0`; `rain_3d` = first 3 days precipitation.
- If `rain_3d ≥ 5 mm` → **wait** (name the first day with ≥ 2 mm).
- Else `net = crop_use_7d − 0.8 × rain_7d`; `net > 20 mm` → **water_within_2_days**, else **no_water_needed**.
- Rice note in reply: standing-water fields are judged by the farmer; we only add the rain advice.

**Spray window:** first hour between 06:00 and 17:00 in the next 72 h with wind < 15 km/h and no rain (precip < 0.2 mm and probability < 30 %) in that hour and the next 6 hours.

**Leaf decision:**
- `retake` if Gemini says not a leaf or photo not ok, or model top is "Invalid".
- `not_sure` if model's top crop ≠ farmer's crop, or Gemini's chosen label ≠ model's in-crop label, or model in-crop score < threshold (start 0.6, tune with the eval in Phase 1).
- `healthy` if both say healthy.
- else `confident`.

**Spray rules (`spray_rules.json`):** fungal_disease → fungicide; insect_pest → insecticide; weed → herbicide; nutrient_deficiency → fertilizer; healthy → none; unknown → ask_officer. No bottle while sick → need_bottle.

**Safety (non-negotiable):** never output a dose or quantity of any chemical; name only the product type; always say "follow the label and confirm with your agriculture officer" when a spray is involved; never claim certainty when the verdict is not_sure.

---

## 7. Disease model quality (the most important part)

The model must work well on real-world internet photos and our own photos, not just its training set.

- Build `data/eval/` with **at least 15 images per class** for: wheat healthy, wheat yellow rust, wheat brown rust, rice healthy, rice brown spot, rice leaf blast, plus **10 "not a leaf / other crop"** images. Use varied sources: field photos, close-ups, different light. Record `source_url` and licence for every image in `manifest.csv`. Do not commit the images.
- Public images may overlap the model's training data, so results can look better than reality. Keep a separate **hold-out of our own phone photos** (from the user) and report it separately.
- `scripts/eval_disease.py` prints: overall accuracy, per-class precision/recall, confusion matrix, crop-confusion rate, and accuracy at confidence thresholds 0.4–0.9. Saves `data/eval/report.md`.
- Improvements to try, measured one at a time: correct preprocessing from the model's image processor; centre crop vs full image; test-time augmentation (original + horizontal flip, average scores); crop-restricted scoring; Gemini choosing from the same candidate labels as a second opinion. Keep only what improves the hold-out numbers.
- Fine-tuning is allowed (approved 2026-11-26): training photos must be openly licensed, must not overlap `data/eval`, and some whole sources stay out of training so the eval can report an 'unseen' group.
- Pick the confidence threshold from the eval and write it in `config.py` with the numbers that justify it.

---

## 8. How to work (rules for Claude Code)

1. **One module at a time.** Do only the current prompt. Do not start the next module.
2. For every module: write code → write `tests/test_<module>.py` → run `pytest` → run the module's smoke script on real inputs → paste the real output → update `PROGRESS.md` (what works, what was tested, known limits).
3. **Stop at the end of each module** and show: files changed, test results, smoke output, anything that needs the user (keys, photos, decisions).
4. Never fake results, never hard-code expected outputs to pass tests, never mark a step done without running it.
5. Every external call (Gemini, MCP, Open-Meteo, edge-tts) has a 20 s timeout, one retry, and a safe fallback that is clearly flagged in `warnings`.
6. Log each step `{agent, tool, via: mcp|python|gemini|model, status, detail_en, ms}`. These steps appear on screen and prove the agent behaviour to judges.
7. Keep secrets only in `.env` locally and Secret Manager on Cloud Run. Before every commit, check that no key is in the diff.
8. Simple, readable code with docstrings; the team must be able to explain it.

---

## 9. Phases (prompts are in PROMPTS.md)

| Phase | Module | Done when |
|---|---|---|
| 0 | Setup and environment check | All checks green (Python, Node, ffmpeg, Gemini key, model download, both MCP servers list their tools) |
| 1 | Disease model + evaluation | Eval report produced; threshold chosen; hold-out numbers recorded |
| 2 | Leaf check (OpenCV + Gemini + decision) | Tests pass; decision table correct on eval images |
| 3 | Weather and water (direct + rules) | Tests pass; real forecast for Chiniot and Faisalabad looks sensible |
| 4 | Bottle + spray rules | Tests pass; real bottle photos read correctly |
| 5 | Listener (voice) | Real Urdu voice notes understood |
| 6 | Reply + Urdu voice | Urdu reviewed by a native speaker; mp3 plays |
| 7 | MCP servers via ADK | Agent calls Open-Meteo MCP and file-system MCP in a test |
| 8 | Boss agent + fallback pipeline | Full run returns AnalyzeResponse with MCP steps; fallback works |
| 9 | FastAPI API + records | curl tests pass; log and report written |
| 10 | First Cloud Run deploy (API only) | Live `/api/health` and `/api/analyze` work over HTTPS |
| 11 | Frontend (functional) | One screen works end to end on a phone |
| 12 | Frontend design with MotionSites | Polished, still fully functional, fast on mobile |
| 13 | Final deploy, demo hardening, README, video checklist | Live link works on a phone; demo cases pass 5 times |
