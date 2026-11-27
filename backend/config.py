"""Settings for Zarkhez AI, read from environment variables (.env locally).

Keep every tunable number here with a comment saying where it comes from.
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

# ---------------------------------------------------------------- Gemini
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-latest")

# ---------------------------------------------------------------- Listener (Phase 5)
FFMPEG = os.getenv("FFMPEG_PATH", "ffmpeg")  # must be on PATH, or give the full path
FFMPEG_TIMEOUT_S = 20  # section 8: every external call 20 s
AUDIO_MAX_S = 60  # longer voice notes are cut to the first 60 s (keeps Gemini tokens low)

# ---------------------------------------------------------------- Disease model
# Base model: wambugu71/crop_leaf_diseases_vit (Hugging Face). We FINE-TUNED it on
# 441 CC BY 4.0 wheat/rice photos (backend/scripts/train_disease.py, ~2.5 min on CPU);
# the result lives in models/crop_leaf_diseases_vit_ft and is the default.
# models/crop_leaf_diseases_vit is the untouched original (same files as the Hub).
# If the chosen folder is missing, disease.py downloads the original from the Hub.
DISEASE_MODEL_ID = os.getenv("DISEASE_MODEL_ID", "wambugu71/crop_leaf_diseases_vit")
DISEASE_MODEL_DIR = Path(os.getenv("DISEASE_MODEL_DIR", ROOT_DIR / "models" / "crop_leaf_diseases_vit_ft"))

# Settings chosen with backend/scripts/eval_disease.py, 2026-11-26 (data/eval/report.md).
# Test set: 162 CC BY 4.0 internet photos, none used in training; "unseen" = 35 of them
# from 3 sources that were never used for training. NO own phone photos yet.
# "gate" scoring = what the app does: Invalid or top label on another crop -> not sure,
# else the in-crop label. Precision of confident answers / share of photos answered:
#                         original model            fine-tuned model
#   all 162,  t=0.6       77.3% / 67.9%             93.4% / 74.7%
#   all 162,  t=0.7       79.4% / 63.0%             94.8% / 71.0%
#   unseen 35, t=0.7      (2 of 35 answered)        66.7% / 34.3%
#   plain accuracy, all   59.3%                     79.0%
# TTA (flip average) and centre crop changed only 1 to 3 photos -> off.
# "Crop to the leaf on a plain background" lowered accuracy -> removed.
# Threshold 0.7: ~95% of confident answers right on the test photos, 71% answered.
# Re-check with the team's own phone photos (data/eval/images/own/).
DISEASE_TTA = os.getenv("DISEASE_TTA", "false").lower() == "true"  # original + horizontal flip
DISEASE_CROP_MODE = os.getenv("DISEASE_CROP_MODE", "full")  # "full" image or "center" square crop
DISEASE_CONFIDENCE_THRESHOLD = float(os.getenv("DISEASE_CONFIDENCE_THRESHOLD", "0.7"))

# ---------------------------------------------------------------- Weather and water (Phase 3)
OPEN_METEO_URL = os.getenv("OPEN_METEO_URL", "https://api.open-meteo.com/v1/forecast")
WEATHER_TIMEZONE = "Asia/Karachi"
WEATHER_TIMEOUT_S = 20  # CLAUDE.md section 8: every external call 20 s, one retry
# Offline fallback: a real Open-Meteo response for Chiniot, saved by weather.save_sample().
FORECAST_SAMPLE_PATH = ROOT_DIR / "data" / "samples" / "forecast_chiniot.json"

# Demo farm locations (city centres, decimal degrees).
LOCATIONS = {
    "chiniot": (31.72, 72.98),
    "faisalabad": (31.42, 73.08),
}

# Crop coefficients Kc per stage. APPROXIMATE values in the spirit of FAO-56
# (Allen et al. 1998, Irrigation and Drainage Paper 56, table 12: wheat Kc_ini 0.3-0.7,
# Kc_mid 1.15, Kc_end 0.25-0.4; rice Kc_ini 1.05, Kc_mid 1.20, Kc_end 0.90-0.60).
# Simplified to one number per stage the farmer can name; not calibrated for Punjab.
KC = {
    "wheat": {"sown": 0.4, "tillering": 0.75, "heading": 1.15, "ripening": 0.4},
    "rice": {"transplanted": 1.05, "tillering": 1.1, "flowering": 1.2, "ripening": 0.9},
}
DEFAULT_STAGE = {"wheat": "tillering", "rice": "tillering"}  # used (with a warning) if the stage is unknown

# Water rules (CLAUDE.md section 6).
RAIN_WAIT_3D_MM = 5.0  # rain in the first 3 days >= this -> wait
RAIN_DAY_MM = 2.0  # "the rain day" we name = first day with >= this
EFFECTIVE_RAIN_FACTOR = 0.8  # share of the 7-day rain counted as useful
WATER_NET_MM = 20.0  # crop use - useful rain > this -> water within 2 days

# Spray window rules (CLAUDE.md section 6).
SPRAY_START_HOUR = 6  # first allowed start hour (local)
SPRAY_END_HOUR = 17  # last allowed start hour (local)
SPRAY_LOOKAHEAD_H = 72  # search the next 72 hours
SPRAY_MAX_WIND_KMH = 15.0
SPRAY_MAX_RAIN_MM = 0.2  # per hour
SPRAY_MAX_RAIN_PROB = 30.0  # percent
SPRAY_DRY_HOURS_AFTER = 6  # the start hour AND the next 6 hours must be dry and calm

# Optional "days since last watering" (user approved 2026-11-27). When the farmer gives it,
# we estimate water used from the soil since then: Kc x (average forecast ET0) x days,
# assuming the past days were like the coming week, plus crop use in the next 2 days
# minus useful rain in those 2 days. Above the readily available water -> water within 2 days.
# APPROXIMATE, not calibrated: FAO-56 RAW = p x TAW (wheat p 0.55; loam TAW ~140 mm/m;
# young wheat roots ~0.45 m -> ~35 mm). This puts the first wheat watering about 3 weeks
# after sowing in Punjab winter (ET0 ~2 mm/day), as farmers usually do.
# Rice: puddled fields with standing water; ~30 mm before re-flooding (about 5-7 days in summer).
SOIL_READY_WATER_MM = {"wheat": 35.0, "rice": 30.0}
WATER_LOOKAHEAD_DAYS = 2  # "water within 2 days"

# ---------------------------------------------------------------- MCP servers (Phase 7)
# Both MCP servers run as child processes over stdio (started by Google ADK McpToolset).
# "--prefer-offline" makes npx use its cached package instead of asking the npm registry
# on every start: on this PC startup went from ~29 s to ~2 s (2026-11-27). The first ever
# run still downloads the package. Cloud Run (Phase 10) pre-installs both at build time.
NPX = os.getenv("NPX_PATH", "npx")
OPEN_METEO_MCP_ARGS = ["-y", "--prefer-offline", "-p", "open-meteo-mcp-server", "open-meteo-mcp-server"]
FILESYSTEM_MCP_ARGS = ["-y", "--prefer-offline", "@modelcontextprotocol/server-filesystem"]  # + FARM_RECORDS_DIR
# The one folder the file-system MCP may touch (Cloud Storage mount on Cloud Run).
FARM_RECORDS_DIR = Path(os.getenv("FARM_RECORDS_DIR") or ROOT_DIR / "farm_records").resolve()  # empty = default
FARM_LOG_NAME = "log.md"
# Real tool names, listed by backend/scripts/check_env.py in Phase 0.
MCP_WEATHER_TOOLS = ["weather_forecast"]
MCP_FILE_TOOLS = ["write_file", "append_file", "read_text_file", "list_directory"]
MCP_START_TIMEOUT_S = 60  # connecting to a server (npx start); first start can be slow
MCP_CALL_TIMEOUT_S = 20  # CLAUDE.md section 8: every external call 20 s, one retry

# ---------------------------------------------------------------- Boss agent (Phase 8)
APP_NAME = "zarkhez"
AGENT_TIMEOUT_S = 60  # PROMPTS.md Phase 8: agent errors or takes longer -> fixed-order pipeline fallback
FILES_DIR = ROOT_DIR / "files"  # generated mp3 + marked images, served at /files in Phase 9
