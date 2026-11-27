"""Zarkhez AI web API (FastAPI).

Routes (CLAUDE.md section 5.11-5.12):
  GET  /api/health              cheap status check (no Gemini call, never shows a key)
  POST /api/analyze             multipart: audio, leaf, bottle (files, all optional);
                                text, lat, lon, crop, stage, place (form fields)
                                -> AnalyzeResponse. Runs the ADK boss agent; if it fails the
                                fixed pipeline runs instead (flagged in warnings).
  POST /api/report/{run_id}     writes the evidence report through the file-system MCP
                                -> {report_path, steps[]}
  GET  /files/{run_id}/{name}   generated mp3 / marked leaf image (path-traversal safe)
  GET  /api/demo                names of saved real demo runs
  GET  /api/demo/{name}         a saved real run (backend/demo/<name>.json)

Every error is friendly JSON, never a stack trace:
  {"error": {"code": ..., "message_en": ..., "message_ur": ..., "field": ...}}

Uploads are saved under files/<run_id>/ and each run's response is saved as
files/<run_id>/run.json so /api/report/{run_id} still works after a restart.
In production, web/dist (the React app) is served at "/" if it exists.

Run locally:  .venv\\Scripts\\python -m uvicorn backend.main:app --port 8000
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
import time
import uuid
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from backend import config
from backend.agent import runner, steps
from backend.agent.store import RUN_ID_RE, RunState
from backend.schemas import AnalyzeResponse, RunInputs
from backend.tools import weather

log = logging.getLogger("zarkhez.api")

MAX_UPLOAD_BYTES = 8 * 1024 * 1024  # 8 MB per file
MAX_BODY_BYTES = 3 * MAX_UPLOAD_BYTES + 1024 * 1024  # 3 files + form fields
DEMO_DIR = config.ROOT_DIR / "backend" / "demo"
DEMO_NAME_RE = re.compile(r"^[a-z0-9_]{1,40}$")
FILE_NAME_RE = re.compile(r"^[A-Za-z0-9_-][A-Za-z0-9_.-]{0,99}$")
SERVED_TYPES = {".mp3": "audio/mpeg", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
                ".webp": "image/webp"}
RUN_FILE = "run.json"
ALLOWED_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"] + [
    o.strip() for o in os.getenv("EXTRA_CORS_ORIGINS", "").split(",") if o.strip()]

# Friendly messages: (English, simple Urdu)
MSG = {
    "file_too_large": ("The file is too big. Please send a file smaller than 8 MB.",
                       "فائل بہت بڑی ہے۔ 8 ایم بی سے چھوٹی فائل بھیجیں۔"),
    "body_too_large": ("The upload is too big. Each file must be smaller than 8 MB.",
                       "بھیجی گئی فائلیں بہت بڑی ہیں۔ ہر فائل 8 ایم بی سے چھوٹی ہو۔"),
    "not_an_image": ("This file is not a photo. Please send a JPG, PNG or WEBP photo.",
                     "یہ تصویر نہیں ہے۔ براہ کرم موبائل کیمرے کی تصویر بھیجیں۔"),
    "not_audio": ("This file is not a voice note. Please record again.",
                  "یہ آواز کا پیغام نہیں ہے۔ دوبارہ ریکارڈ کریں۔"),
    "empty_request": ("Please record a voice note, type a message or add a photo.",
                      "آواز کا پیغام ریکارڈ کریں، لکھ کر بھیجیں یا تصویر لگائیں۔"),
    "bad_crop": ("Please choose the crop: wheat or rice.", "فصل چنیں: گندم یا دھان۔"),
    "bad_stage": ("This crop stage is not known. Please choose it from the list.",
                  "فصل کا یہ مرحلہ معلوم نہیں۔ فہرست میں سے چنیں۔"),
    "bad_location": ("The location is not valid. Please allow location and try again.",
                     "مقام درست نہیں۔ لوکیشن کی اجازت دیں اور دوبارہ کوشش کریں۔"),
    "bad_input": ("Some details were missing or wrong. Please try again.",
                  "کچھ معلومات کم یا غلط تھیں۔ دوبارہ کوشش کریں۔"),
    "run_not_found": ("This advice record was not found. Please ask again.",
                      "یہ ریکارڈ نہیں ملا۔ دوبارہ پوچھیں۔"),
    "not_found": ("Not found.", "یہ چیز نہیں ملی۔"),
    "server_error": ("Something went wrong on our side. Please try again in a minute.",
                     "ہماری طرف سے کچھ خرابی ہوئی۔ ایک منٹ بعد دوبارہ کوشش کریں۔"),
}


class ApiError(Exception):
    """An error with a friendly English + Urdu message (see MSG)."""

    def __init__(self, status: int, code: str, field: Optional[str] = None, detail_en: Optional[str] = None):
        super().__init__(code)
        self.status, self.code, self.field, self.detail_en = status, code, field, detail_en


def error_json(status: int, code: str, field: Optional[str] = None, detail_en: Optional[str] = None) -> JSONResponse:
    en, ur = MSG.get(code, MSG["server_error"])
    body = {"code": code, "message_en": en, "message_ur": ur}
    if field:
        body["field"] = field
    if detail_en:
        body["detail_en"] = detail_en
    return JSONResponse(status_code=status, content={"error": body})


# ------------------------------------------------------------------ app


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load the disease model once at start (PRELOAD_MODEL=false skips it)."""
    if os.getenv("PRELOAD_MODEL", "true").lower() == "true":
        try:
            from backend.tools import disease
            await asyncio.to_thread(disease.load_model)
        except Exception as exc:  # noqa: BLE001 - the leaf step has its own fallback
            log.warning("disease model preload failed: %s", exc)
    yield


app = FastAPI(title="Zarkhez AI", version="0.9", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=ALLOWED_ORIGINS, allow_methods=["GET", "POST"],
                   allow_headers=["*"])


@app.middleware("http")
async def limit_body(request: Request, call_next):
    """Refuse a body over MAX_BODY_BYTES before reading it (when the size is announced)."""
    size = request.headers.get("content-length")
    if size and size.isdigit() and int(size) > MAX_BODY_BYTES:
        return error_json(413, "body_too_large")
    return await call_next(request)


@app.exception_handler(ApiError)
async def _api_error(request: Request, exc: ApiError):
    return error_json(exc.status, exc.code, exc.field, exc.detail_en)


@app.exception_handler(RequestValidationError)
async def _validation_error(request: Request, exc: RequestValidationError):
    fields = [".".join(str(x) for x in e.get("loc", [])[1:]) for e in exc.errors()]
    return error_json(422, "bad_input", ", ".join(f for f in fields if f) or None)


@app.exception_handler(StarletteHTTPException)
async def _http_error(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return error_json(404, "not_found")
    if exc.status_code == 405:
        return error_json(405, "bad_input", detail_en="Method not allowed.")
    return error_json(exc.status_code, "server_error" if exc.status_code >= 500 else "bad_input")


@app.exception_handler(Exception)
async def _any_error(request: Request, exc: Exception):
    log.exception("unhandled error")
    return error_json(500, "server_error")


# ------------------------------------------------------------------ helpers


def files_dir() -> Path:
    """config.FILES_DIR, read at call time (tests point it at a temp folder)."""
    return Path(config.FILES_DIR)


def image_kind(head: bytes) -> Optional[str]:
    """File extension from the first bytes, or None if not JPEG / PNG / WEBP."""
    if head[:3] == b"\xff\xd8\xff":
        return ".jpg"
    if head[:8] == b"\x89PNG\r\n\x1a\n":
        return ".png"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return ".webp"
    return None


def audio_kind(head: bytes) -> Optional[str]:
    """File extension from the first bytes, or None if not a known audio container."""
    if head[:4] == b"\x1a\x45\xdf\xa3":
        return ".webm"
    if head[:4] == b"OggS":
        return ".ogg"
    if head[:4] == b"RIFF" and head[8:12] == b"WAVE":
        return ".wav"
    if head[4:8] == b"ftyp":
        return ".m4a"
    if head[:3] == b"ID3" or (len(head) > 1 and head[0] == 0xFF and (head[1] & 0xE0) == 0xE0):
        return ".mp3"
    if head[:4] == b"fLaC":
        return ".flac"
    return None


def _given(upload: Optional[UploadFile]) -> bool:
    """Browsers send an empty part when no file was chosen."""
    return upload is not None and bool(upload.filename)


async def save_upload(upload: UploadFile, field: str, folder: Path) -> str:
    """Check size and type, save as files/<run_id>/upload_<field><ext>, return the path."""
    data = await upload.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise ApiError(413, "file_too_large", field)
    ctype = (upload.content_type or "").lower()
    if field == "audio":
        ok_type = ctype.startswith(("audio/", "video/webm", "video/mp4", "video/ogg", "application/octet-stream"))
        ext = audio_kind(data[:16]) if data else None
        if not (ok_type and ext):
            raise ApiError(415, "not_audio", field)
    else:
        ok_type = ctype.startswith(("image/", "application/octet-stream"))
        ext = image_kind(data[:16]) if data else None
        if not (ok_type and ext):
            raise ApiError(415, "not_an_image", field)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"upload_{field}{ext}"
    path.write_bytes(data)
    return str(path)


def _float(value: Optional[str], low: float, high: float, field: str) -> Optional[float]:
    if value is None or not str(value).strip():
        return None
    try:
        num = float(value)
    except ValueError:
        raise ApiError(422, "bad_location", field) from None
    if not (low <= num <= high):
        raise ApiError(422, "bad_location", field)
    return num


def save_run(inputs: RunInputs, resp: AnalyzeResponse) -> Path:
    """files/<run_id>/run.json: the inputs and the full response of one run."""
    folder = files_dir() / resp.run_id
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / RUN_FILE
    path.write_text(json.dumps({"inputs": inputs.model_dump(), "response": resp.model_dump()},
                               ensure_ascii=False, indent=1), encoding="utf-8")
    return path


def load_run(run_id: str) -> tuple[RunInputs, AnalyzeResponse]:
    """Read a saved run; ApiError 404 if there is none."""
    if not RUN_ID_RE.match(run_id or ""):
        raise ApiError(404, "run_not_found")
    path = files_dir() / run_id / RUN_FILE
    if not path.is_file():
        raise ApiError(404, "run_not_found")
    data = json.loads(path.read_text(encoding="utf-8"))
    return RunInputs.model_validate(data["inputs"]), AnalyzeResponse.model_validate(data["response"])


def run_from_saved(inputs: RunInputs, resp: AnalyzeResponse) -> RunState:
    """Rebuild a RunState (for the report builders) from a saved run."""
    return RunState(run_id=resp.run_id, inputs=inputs, request=resp.request, water=resp.water, leaf=resp.leaf,
                    bottle=resp.bottle, spray=resp.spray, reply=resp.reply, log_written=resp.log_written,
                    report_path=resp.report_path)


# ------------------------------------------------------------------ routes


@app.get("/api/health")
async def health() -> dict:
    """Cheap status: no Gemini call, no MCP start, and never the key itself."""
    return {
        "status": "ok",
        "app": "zarkhez-ai",
        "version": app.version,
        "gemini_model": config.GEMINI_MODEL,
        "gemini_key_set": bool(os.getenv("GOOGLE_API_KEY")) or os.getenv("GOOGLE_GENAI_USE_VERTEXAI", "") == "true",
        "farm_records_ready": Path(config.FARM_RECORDS_DIR).is_dir(),
        "disease_model_on_disk": Path(config.DISEASE_MODEL_DIR).is_dir(),
        "time_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze(
    audio: Optional[UploadFile] = File(None),
    leaf: Optional[UploadFile] = File(None),
    bottle: Optional[UploadFile] = File(None),
    text: Optional[str] = Form(None),
    lat: Optional[str] = Form(None),
    lon: Optional[str] = Form(None),
    crop: Optional[str] = Form(None),
    stage: Optional[str] = Form(None),
    place: Optional[str] = Form(None),
) -> AnalyzeResponse:
    """One farmer request: voice/text + photos -> agent (pipeline on failure) -> saved AnalyzeResponse."""
    crop = (crop or "").strip().lower()
    if crop not in config.KC:
        raise ApiError(422, "bad_crop", "crop")
    stage = (stage or "").strip().lower()
    if stage and stage not in config.KC[crop]:
        raise ApiError(422, "bad_stage", "stage")
    text = (text or "").strip()[:2000] or None
    if not (text or _given(audio) or _given(leaf) or _given(bottle)):
        raise ApiError(400, "empty_request")
    la, lo = _float(lat, -90, 90, "lat"), _float(lon, -180, 180, "lon")
    location_note = None
    if la is None or lo is None:
        la, lo = config.LOCATIONS["chiniot"]
        place = place or "Chiniot"
        location_note = "Location was not sent; the Chiniot forecast was used (DEFAULT, not the farm's own spot)."

    run_id = uuid.uuid4().hex[:12]
    folder = files_dir() / run_id
    paths: dict[str, Optional[str]] = {}
    for field, upload in (("audio", audio), ("leaf", leaf), ("bottle", bottle)):
        paths[field] = await save_upload(upload, field, folder) if _given(upload) else None

    # The request time is fixed here, so a report written later still shows when the farmer asked.
    asked_at = datetime.now(weather.PKT).strftime("%Y-%m-%dT%H:%M")
    inputs = RunInputs(crop=crop, stage=stage, lat=la, lon=lo, place=(place or "").strip()[:80],
                       audio_path=paths["audio"], text=text, leaf_photo=paths["leaf"], bottle_photo=paths["bottle"],
                       now=asked_at)
    try:
        resp = await runner.analyze(inputs, run_id=run_id)
    except Exception as exc:  # noqa: BLE001 - runner.analyze should never raise; if it does, plain pipeline
        log.exception("agent runner raised")
        resp = await runner.analyze(inputs, run_id=run_id, use_agent=False)
        resp.mode = "pipeline"
        resp.warnings.insert(0, f"FALLBACK: the agent runner crashed ({type(exc).__name__}); "
                                "the fixed pipeline ran instead.")
    if location_note:
        resp.warnings.insert(0, location_note)
    save_run(inputs, resp)
    return resp


@app.post("/api/report/{run_id}")
async def report(run_id: str) -> dict:
    """Evidence report for one saved run, written through the file-system MCP (plain write as backup)."""
    inputs, resp = load_run(run_id)
    run = run_from_saved(inputs, resp)
    out = await steps.do_report_direct(run)
    out.step.by = "app"
    resp.report_path = run.report_path
    resp.steps.append(out.step)
    for w in run.warnings:
        if w not in resp.warnings:
            resp.warnings.append(w)
    save_run(inputs, resp)
    return {"run_id": run_id, "report_path": run.report_path, "steps": [out.step.model_dump()],
            "warnings": run.warnings}


@app.api_route("/files/{run_id}/{name}", methods=["GET", "HEAD"])
async def get_file(run_id: str, name: str):
    """A generated mp3 or image of one run. Only plain names inside files/<run_id>/ are served."""
    if not RUN_ID_RE.match(run_id) or not FILE_NAME_RE.match(name) or ".." in name:
        raise ApiError(404, "not_found")
    ext = Path(name).suffix.lower()
    if ext not in SERVED_TYPES:
        raise ApiError(404, "not_found")
    base = (files_dir() / run_id).resolve()
    path = (base / name).resolve()
    if path.parent != base or not path.is_file():
        raise ApiError(404, "not_found")
    return FileResponse(path, media_type=SERVED_TYPES[ext])


@app.get("/api/demo")
async def demo_list() -> dict:
    """Names of the saved real demo runs."""
    names = sorted(p.stem for p in DEMO_DIR.glob("*.json") if DEMO_NAME_RE.match(p.stem)) if DEMO_DIR.is_dir() else []
    return {"demos": names}


@app.get("/api/demo/{name}")
async def demo(name: str):
    """A saved real run (recorded with curl in Phase 9), for the demo screen."""
    if not DEMO_NAME_RE.match(name):
        raise ApiError(404, "not_found", "name")
    path = DEMO_DIR / f"{name}.json"
    if not path.is_file():
        raise ApiError(404, "not_found", "name")
    return JSONResponse(json.loads(path.read_text(encoding="utf-8")))


# React app (Phase 11+). Mounted last so the API routes win.
_WEB_DIST = config.ROOT_DIR / "web" / "dist"
if (_WEB_DIST / "index.html").is_file():
    app.mount("/", StaticFiles(directory=_WEB_DIST, html=True), name="web")
