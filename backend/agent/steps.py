"""The work behind every tool, shared by the boss agent and the fixed pipeline.

Each do_* function takes a RunState, calls one Phase 1-6 module, stores the
result in the run and returns an Outcome:
- summary: a SMALL dict for Gemini (no photos, no 168-hour forecast, no maths
  left to do: the numbers are already decided by plain Python).
- step: one step-log line {agent, tool, via, status, detail_en, ms}.

The modules never raise; these functions also catch anything unexpected, so a
tool call can only end in a flagged step, never in a crash.
Blocking work (model, OpenCV, Gemini over HTTP) runs in a thread, so the agent
can run several tools at the same time.
"""

from __future__ import annotations

import asyncio
import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

from backend import config
from backend.agent import mcp
from backend.agent.store import RunState
from backend.schemas import Step
from backend.tools import bottle, disease, leaf, listen, records, reply, spray, voice, weather


@dataclass
class Outcome:
    summary: dict
    step: Step


def _ms(t0: float) -> int:
    return int((time.perf_counter() - t0) * 1000)


def _fail(agent: str, tool: str, via: str, exc: Exception, t0: float) -> Outcome:
    msg = f"{type(exc).__name__}: {exc}"
    return Outcome({"error": f"{tool} failed: {msg}"},
                   Step(agent=agent, tool=tool, via=via, status="error", detail_en=msg[:300], ms=_ms(t0)))


def _when(run: RunState) -> str:
    return run.now().strftime("%Y-%m-%d %H:%M")


# ------------------------------------------------------------------ 1. listener


async def do_understand(run: RunState) -> Outcome:
    """Listener: what does the farmer want? (voice note / text, plus the photos sent)."""
    t0 = time.perf_counter()
    i = run.inputs
    try:
        req = await asyncio.to_thread(listen.understand, i.audio_path, i.text, i.crop,
                                      bool(i.leaf_photo), bool(i.bottle_photo))
    except Exception as exc:  # noqa: BLE001
        return _fail("listener", "understand_request", "gemini", exc, t0)
    run.request = req
    for w in req.warnings:
        run.warn(w)
    flagged = any("FALLBACK" in w for w in req.warnings)
    asked = [k for k in ("water", "leaf", "spray") if getattr(req, f"wants_{k}")]
    summary = {
        "crop": req.crop,
        "stage": i.stage or config.DEFAULT_STAGE.get(i.crop, ""),
        "wants_water": req.wants_water,
        "wants_leaf": req.wants_leaf,
        "wants_spray": req.wants_spray,
        "has_leaf_photo": bool(i.leaf_photo),
        "has_bottle_photo": bool(i.bottle_photo),
        "summary_en": req.summary_en,
        "weather_args": mcp.forecast_args(i.lat, i.lon),
        "log_path": mcp.log_path(),
        "report_approved": i.report_approved,
    }
    if i.report_approved:
        summary["report_path"] = report_path(run)
    src = {"gemini_audio": "voice note", "gemini_text": "typed text", "keywords": "keywords", "photos": "photos only"}
    detail = (f"Understood from {src.get(req.source, req.source)} ({req.language}): asks "
              f"{', '.join(asked) or 'nothing'}; crop {req.crop}. {req.summary_en}")
    return Outcome(summary, Step(agent="listener", tool="understand_request",
                                 via="gemini" if req.source.startswith("gemini") else "python",
                                 status="fallback" if flagged else "ok", detail_en=detail[:400], ms=_ms(t0)))


# ------------------------------------------------------------------ 2. weather and water


async def do_forecast_direct(run: RunState) -> Outcome:
    """Pipeline only: forecast via the Open-Meteo MCP without Gemini (REST backup inside)."""
    t0 = time.perf_counter()
    try:
        fc, st = await mcp.get_forecast_mcp(run.inputs.lat, run.inputs.lon)
    except Exception as exc:  # noqa: BLE001
        return _fail("weather", "weather_forecast", "mcp", exc, t0)
    run.forecast = fc
    for w in fc.warnings:
        run.warn(w)
    return Outcome({"forecast_id": f"mcp:{run.run_id}", "days": len(fc.days)},
                   Step(agent="weather", tool="weather_forecast", via=st["via"], status=st["status"],
                        detail_en=st["detail_en"], ms=st["ms"]))


def keep_mcp_forecast(run: RunState, result: Any) -> tuple[dict, Step]:
    """Agent path: the MCP weather_forecast result arrives here (after_tool_callback).

    The full forecast stays in the run; Gemini gets a short summary and a
    forecast_id to pass to decide_water_and_spray.
    """
    err = mcp.result_error(result)
    if not err:
        fc = weather.normalise(result, source="open-meteo-mcp")
        if fc.days:
            run.forecast = fc
            for w in fc.warnings:
                run.warn(w)
            rain = round(sum(d.rain_mm or 0.0 for d in fc.days), 1)
            summary = {"forecast_id": f"mcp:{run.run_id}", "ok": True, "days": len(fc.days), "hours": len(fc.hours),
                       "note": "Full forecast kept by the app. Pass forecast_id to decide_water_and_spray."}
            return summary, Step(agent="weather", tool="weather_forecast", via="mcp", status="ok",
                                 detail_en=f"Open-Meteo MCP: {len(fc.days)} days, {len(fc.hours)} hours, "
                                           f"{rain} mm rain in 7 days.")
        err = "no daily data: " + "; ".join(fc.warnings)
    run.forecast_error = err[:300]
    return ({"ok": False, "error": f"weather_forecast failed: {err[:200]}. Still call decide_water_and_spray; "
                                   "the app will use its backup."},
            Step(agent="weather", tool="weather_forecast", via="mcp", status="error", detail_en=err[:300]))


async def do_water(run: RunState, forecast_json: Optional[str] = None) -> Outcome:
    """Weather & water: FAO-56 water rule + spray window (plain Python, section 6)."""
    t0 = time.perf_counter()
    fc = run.forecast
    status, note = "ok", ""
    if fc is None and forecast_json and forecast_json.strip().startswith("{"):
        try:  # the agent passed real forecast JSON (not expected, but accepted)
            parsed = weather.normalise(json.loads(forecast_json), source="open-meteo-mcp")
            fc = parsed if parsed.days else None
        except Exception:  # noqa: BLE001
            fc = None
    if fc is None:
        if not run.forecast_error:
            return Outcome({"error": "No forecast yet. Call weather_forecast with weather_args first."},
                           Step(agent="weather", tool="decide_water_and_spray", via="python", status="error",
                                detail_en="Called before any forecast was fetched.", ms=_ms(t0)))
        fc = await asyncio.to_thread(weather.get_forecast_direct, run.inputs.lat, run.inputs.lon)
        fc.warnings.insert(0, f"FALLBACK: Open-Meteo MCP failed ({run.forecast_error}); used the direct Open-Meteo REST call.")
        run.forecast = fc
        for w in fc.warnings:
            run.warn(w)
        status, note = "fallback", f" Forecast from backup ({fc.source})."
    try:
        req = run.request
        res = weather.water_and_spray(fc, run.inputs.crop, run.inputs.stage, now=run.now(),
                                      days_since_water=req.days_since_water if req else None)
    except Exception as exc:  # noqa: BLE001
        return _fail("weather", "decide_water_and_spray", "python", exc, t0)
    run.water = res
    sw = res.spray_window
    summary = {"decision": res.decision, "reason_en": res.reason_en,
               "spray_window": {"ok": sw.ok, "start": sw.start, "reason_en": sw.reason_en}}
    detail = (f"FAO-56: crop use {res.crop_use_7d_mm} mm, rain 7d {res.rain_7d_mm} mm -> {res.decision}. "
              f"Spray window: {sw.start if sw.ok else 'none'}.{note}")
    return Outcome(summary, Step(agent="weather", tool="decide_water_and_spray", via="python",
                                 status=status, detail_en=detail, ms=_ms(t0)))


# ------------------------------------------------------------------ 3. leaf check


def _leaf_work(run: RunState):
    path, crop = run.inputs.leaf_photo, run.inputs.crop
    pred = disease.predict(path, crop)
    meas = leaf.measure(path, run.run_id)
    check = leaf.gemini_check(path, crop, leaf.candidate_labels_for(crop))
    return pred, meas, check, leaf.decide_leaf(pred, check, crop, lesion_pct=meas.lesion_pct)


async def do_leaf(run: RunState) -> Outcome:
    """Leaf check: trained model + OpenCV damage % + Gemini second opinion -> plain-code verdict."""
    t0 = time.perf_counter()
    if not run.inputs.leaf_photo:
        return Outcome({"error": "No leaf photo was sent; do not call check_leaf."},
                       Step(agent="leaf", tool="check_leaf", via="model", status="error",
                            detail_en="Called without a leaf photo.", ms=_ms(t0)))
    try:
        pred, meas, check, res = await asyncio.to_thread(_leaf_work, run)
    except Exception as exc:  # noqa: BLE001
        return _fail("leaf", "check_leaf", "model", exc, t0)
    run.leaf, run.leaf_marked_path = res, meas.marked_image_path
    status = "ok"
    if pred.error:
        run.warn(f"FALLBACK: disease model failed ({pred.error}).")
        status = "fallback"
    if check.error:
        run.warn(f"FALLBACK: Gemini leaf check failed ({check.error}); verdict cannot be confident.")
        status = "fallback"
    summary = {"verdict": res.verdict, "label": res.label, "category": res.category, "reason_en": res.reason_en}
    detail = (f"Model: {pred.in_crop_label} {pred.in_crop_score:.2f} (top {pred.top_label}); "
              f"Gemini: {check.chosen_label if not check.error else 'failed'}; damage {meas.lesion_pct} % -> "
              f"{res.verdict}. {res.reason_en}")
    return Outcome(summary, Step(agent="leaf", tool="check_leaf", via="model", status=status,
                                 detail_en=detail[:400], ms=_ms(t0)))


# ------------------------------------------------------------------ 4. bottle + spray


async def do_bottle(run: RunState) -> Outcome:
    """Spray check, part 1: Gemini reads the bottle label; plain code decides the type."""
    t0 = time.perf_counter()
    if not run.inputs.bottle_photo:
        return Outcome({"error": "No bottle photo was sent; do not call check_bottle."},
                       Step(agent="spray", tool="check_bottle", via="gemini", status="error",
                            detail_en="Called without a bottle photo.", ms=_ms(t0)))
    try:
        info = await asyncio.to_thread(bottle.read_bottle, run.inputs.bottle_photo)
    except Exception as exc:  # noqa: BLE001
        return _fail("spray", "check_bottle", "gemini", exc, t0)
    run.bottle = info
    for w in info.warnings:
        run.warn(w)
    summary = {"product_name": info.product_name, "product_type": info.product_type,
               "label_readable": info.label_readable}
    detail = (f"Label: {info.product_name or 'name not read'}; type {info.product_type} "
              f"(decided from {info.type_source}).")
    return Outcome(summary, Step(agent="spray", tool="check_bottle", via="gemini",
                                 status="fallback" if info.error else "ok", detail_en=detail, ms=_ms(t0)))


async def do_spray(run: RunState) -> Outcome:
    """Spray check, part 2: bottle type vs problem (spray_rules.json, plain Python)."""
    t0 = time.perf_counter()
    category = run.leaf.category if run.leaf else "unknown"
    ptype = run.bottle.product_type if run.bottle else None
    try:
        res = spray.check_spray(category, ptype)
    except Exception as exc:  # noqa: BLE001
        return _fail("spray", "check_spray_match", "python", exc, t0)
    run.spray = res
    detail = f"Problem {category}, bottle {ptype or 'none'} -> {res.verdict}. {res.reason_en}"
    return Outcome({"verdict": res.verdict, "reason_en": res.reason_en},
                   Step(agent="spray", tool="check_spray_match", via="python", detail_en=detail[:400], ms=_ms(t0)))


# ------------------------------------------------------------------ 5. reply, voice, records


def _record_args(run: RunState) -> dict:
    i = run.inputs
    return dict(run_id=run.run_id, when=_when(run), place=i.place, crop=i.crop, stage=i.stage,
                request=run.request, water=run.water, leaf=run.leaf, bottle=run.bottle, spray=run.spray,
                reply=run.reply, lat=i.lat, lon=i.lon)


def build_log_line(run: RunState) -> str:
    """The farm-log line from what is decided so far (always plain code, never Gemini)."""
    return records.log_line(**_record_args(run))


def build_report(run: RunState) -> str:
    """The evidence report text from what is decided so far."""
    return records.report_text(**_record_args(run))


def report_path(run: RunState) -> str:
    """Absolute path of this run's report inside FARM_RECORDS_DIR."""
    return str(mcp.records_dir() / records.report_name(run.run_id))


async def do_reply(run: RunState) -> Outcome:
    """Advisor: short Urdu reply (Gemini, safety-checked by code) + Urdu mp3 (edge-tts)."""
    t0 = time.perf_counter()
    facts = {"request": run.request, "leaf": run.leaf, "bottle": run.bottle, "spray": run.spray,
             "crop": run.inputs.crop, "today": run.now().date()}
    if run.needs_weather():
        facts["water"] = run.water
    try:
        rep = await asyncio.to_thread(reply.write_reply, facts)
        vo = await asyncio.to_thread(voice.speak_detail, rep.urdu, run.run_id)
    except Exception as exc:  # noqa: BLE001
        return _fail("advisor", "write_urdu_reply", "gemini", exc, t0)
    run.reply, run.audio_path = rep, vo.path
    for w in rep.warnings + vo.warnings:
        run.warn(w)
    if vo.error:
        run.warn(f"FALLBACK: Urdu voice not made ({vo.error}); text reply only.")
    summary = {"urdu": rep.urdu, "english": rep.english, "voice_note": bool(vo.path)}
    status = "fallback" if rep.source == "template" or vo.error else "ok"
    detail = f"Reply ({rep.source}, {len(rep.urdu)} chars Urdu); voice {vo.voice or 'none'}. {rep.english}"
    return Outcome(summary, Step(agent="advisor", tool="write_urdu_reply", via="gemini", status=status,
                                 detail_en=detail[:400], ms=_ms(t0)))


async def do_log_direct(run: RunState) -> Outcome:
    """Pipeline only: append the log line via the file-system MCP (Python append as backup)."""
    t0 = time.perf_counter()
    run.log_line = build_log_line(run)
    try:
        st = await mcp.append_log_mcp(run.log_line)
    except Exception as exc:  # noqa: BLE001
        return _fail("advisor", "append_file", "mcp", exc, t0)
    run.log_written = True
    if st.get("warning"):
        run.warn(st["warning"])
    return Outcome({"ok": True}, Step(agent="advisor", tool="append_file", via=st["via"], status=st["status"],
                                      detail_en=st["detail_en"], ms=st["ms"]))


async def do_report_direct(run: RunState) -> Outcome:
    """Pipeline only: write the approved report via the file-system MCP (Python write as backup)."""
    t0 = time.perf_counter()
    run.report_text = build_report(run)
    path = report_path(run)
    ts = mcp.files_toolset()
    try:
        await mcp.call_mcp_tool(ts, "write_file", {"path": path, "content": run.report_text}, safe_to_retry=False)
        via, status, detail = "mcp", "ok", f"File-system MCP wrote {Path(path).name}."
    except Exception as exc:  # noqa: BLE001
        Path(path).write_text(run.report_text, encoding="utf-8")
        run.warn(f"FALLBACK: file-system MCP failed ({exc}); report written directly.")
        via, status, detail = "python", "fallback", f"MCP failed, {Path(path).name} written by plain Python."
    finally:
        await ts.close()
    run.report_path = path
    return Outcome({"ok": True}, Step(agent="advisor", tool="write_file", via=via, status=status,
                                      detail_en=detail, ms=_ms(t0)))
