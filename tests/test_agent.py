"""Tests for Phase 8: run store, shared steps, fixed pipeline, agent callbacks, runner fallbacks.

No real Gemini, model, MCP server or edge-tts: every module call is faked, so
these tests check only the wiring and the plain-code rules. One test drives the
real ADK Runner with a scripted fake LLM to check that steps are collected from
events and that a skipped required step triggers the pipeline.
"""

from __future__ import annotations

import asyncio
import types as pytypes
from typing import AsyncGenerator

import pytest
from google.adk.agents import LlmAgent
from google.adk.models import BaseLlm, LlmResponse
from google.genai import types

from backend.agent import agent as advisor
from backend.agent import mcp, runner, steps, store
from backend.pipeline import run_pipeline
from backend.schemas import (BottleInfo, DayWeather, DiseasePrediction, FarmerRequest, Forecast, HourWeather,
                             LeafCheck, LeafMeasure, Reply, RunInputs, VoiceResult)
from backend.tools import bottle, disease, leaf, listen, reply, voice, weather


def run(coro):
    return asyncio.run(coro)


def dry_forecast() -> Forecast:
    days = [DayWeather(date=f"2026-11-{27 + i:02d}" if i < 4 else f"2026-12-0{i - 3}", rain_mm=0, rain_prob=5,
                       et0_mm=2.0, wind_max_kmh=8, tmax_c=24) for i in range(7)]
    hours = [HourWeather(time=f"2026-11-{27 + d}T{h:02d}:00", rain_mm=0, rain_prob=5, wind_kmh=6)
             for d in range(3) for h in range(24)]
    return Forecast(latitude=31.72, longitude=72.98, source="open-meteo-mcp", days=days, hours=hours)


@pytest.fixture
def fakes(monkeypatch, tmp_path):
    """Fake every outside call; record which ones happened."""
    calls: list[str] = []

    def understand(audio, text, crop, has_leaf, has_bottle):
        calls.append("listen")
        t = (text or "").lower()
        return listen.finish(FarmerRequest(transcript=text or "", language="roman_urdu", source="gemini_text",
                                           wants_water="pani" in t, wants_spray="spray" in t, crop=crop),
                             crop, has_leaf, has_bottle)

    def predict(path, crop):
        calls.append("model")
        return DiseasePrediction(top_label="Wheat___Yellow_Rust", top_score=0.95, crop_of_top="wheat",
                                 category="fungal_disease", in_crop_label="Wheat___Yellow_Rust", in_crop_score=0.95)

    async def forecast_mcp(lat, lon):
        calls.append("mcp_forecast")
        return dry_forecast(), {"agent": "weather", "tool": "weather_forecast", "via": "mcp", "status": "ok",
                                "detail_en": "fake", "ms": 1}

    async def append_log(line):
        calls.append("mcp_log")
        return {"agent": "advisor", "tool": "append_file", "via": "mcp", "status": "ok", "detail_en": "fake", "ms": 1}

    monkeypatch.setattr(listen, "understand", understand)
    monkeypatch.setattr(disease, "predict", predict)
    monkeypatch.setattr(leaf, "measure", lambda p, r: (calls.append("opencv"), LeafMeasure(lesion_pct=12.0))[1])
    monkeypatch.setattr(leaf, "candidate_labels_for", lambda crop: ["Wheat___Yellow_Rust", "Wheat___Healthy", "none"])
    monkeypatch.setattr(leaf, "gemini_check", lambda p, c, labels: (calls.append("gemini_leaf"), LeafCheck(
        is_leaf=True, photo_ok=True, crop_seen="wheat", looks_sick=True, chosen_label="Wheat___Yellow_Rust",
        confidence=0.9))[1])
    monkeypatch.setattr(bottle, "read_bottle", lambda p: (calls.append("gemini_bottle"), BottleInfo(
        product_name="Malathion", product_type="insecticide", label_readable=True, type_source="label_words"))[1])
    monkeypatch.setattr(reply, "write_reply", lambda facts: (calls.append("gemini_reply"), Reply(
        urdu="یہ سپرے نہ کریں۔", english="Do not spray this.", source="gemini"))[1])
    monkeypatch.setattr(voice, "speak_detail", lambda u, r: VoiceResult(path=None, voice="fake"))
    monkeypatch.setattr(mcp, "get_forecast_mcp", forecast_mcp)
    monkeypatch.setattr(mcp, "append_log_mcp", append_log)
    monkeypatch.setattr(mcp, "records_dir", lambda root=None: tmp_path)
    return calls


def inputs(**kw) -> RunInputs:
    base = dict(crop="wheat", stage="tillering", lat=31.72, lon=72.98, place="Chiniot", now="2026-11-27T18:00")
    base.update(kw)
    return RunInputs(**base)


# ------------------------------------------------------------------ store and required steps


def test_bad_run_id_rejected():
    with pytest.raises(ValueError):
        store.new_run(inputs(), "../etc")


def test_required_missing_follows_the_request():
    r = store.new_run(inputs(leaf_photo="leaf.jpg"))
    assert runner.required_missing(r) == ["understand_request"]
    r.request = FarmerRequest(wants_leaf=True, crop="wheat")
    assert runner.required_missing(r) == ["check_leaf", "append_file", "write_urdu_reply"]  # no weather needed
    r.request = FarmerRequest(wants_water=True, wants_leaf=True, crop="wheat")
    assert "decide_water_and_spray" in runner.required_missing(r)


def test_required_missing_bottle_and_report():
    r = store.new_run(inputs(bottle_photo="b.jpg", report_approved=True))
    r.request = FarmerRequest(wants_spray=True, crop="wheat")
    m = runner.required_missing(r)
    assert {"check_bottle", "check_spray_match", "write_file", "decide_water_and_spray"} <= set(m)


# ------------------------------------------------------------------ pipeline


def test_pipeline_full_wrong_spray(fakes):
    r = store.new_run(inputs(text="ye spray theek hai? pani bhi?", leaf_photo="l.jpg", bottle_photo="b.jpg"))
    ran = run(run_pipeline(r))
    assert ran == ["understand_request", "weather_forecast", "decide_water_and_spray", "check_leaf", "check_bottle",
                   "check_spray_match", "write_urdu_reply", "append_file"]
    assert r.spray.verdict == "wrong_type" and r.leaf.verdict == "confident"
    assert r.water.decision in ("wait", "water_within_2_days", "no_water_needed")
    assert all(s.by == "pipeline" for s in r.steps) and r.log_written
    assert "wheat tillering" in r.log_line and "spray: wrong_type" in r.log_line


def test_pipeline_leaf_only_skips_weather_and_bottle(fakes):
    r = store.new_run(inputs(text="patta dekho", leaf_photo="l.jpg"))
    ran = run(run_pipeline(r))
    assert "weather_forecast" not in ran and "check_bottle" not in ran and "check_spray_match" not in ran
    assert "mcp_forecast" not in fakes


def test_pipeline_only_missing_keeps_agent_work(fakes):
    r = store.new_run(inputs(text="pani?"))
    run(steps.do_understand(r))
    fakes.clear()
    ran = run(run_pipeline(r, only_missing=True))
    assert "understand_request" not in ran and "listen" not in fakes
    assert ran[:2] == ["weather_forecast", "decide_water_and_spray"]


def test_pipeline_writes_report_only_when_approved(fakes, monkeypatch):
    written = {}

    class FakeTs:
        async def close(self):
            pass

    async def call(ts, name, args, safe_to_retry=True):
        written[name] = args

    monkeypatch.setattr(mcp, "files_toolset", lambda root=None: FakeTs())
    monkeypatch.setattr(mcp, "call_mcp_tool", call)
    r = store.new_run(inputs(text="pani?"))
    run(run_pipeline(r))
    assert not written and r.report_path is None
    r2 = store.new_run(inputs(text="pani?", report_approved=True))
    run(run_pipeline(r2))
    assert "write_file" in written and written["write_file"]["path"].endswith(f"report_{r2.run_id}.md")
    assert "No dose or quantity" in written["write_file"]["content"]


# ------------------------------------------------------------------ step functions


def test_check_leaf_without_photo_is_an_error_not_a_crash(fakes):
    r = store.new_run(inputs(text="x"))
    out = run(steps.do_leaf(r))
    assert "error" in out.summary and out.step.status == "error" and "model" not in fakes


def test_water_before_forecast_asks_for_it():
    r = store.new_run(inputs(text="x"))
    out = run(steps.do_water(r, "mcp:x"))
    assert "Call weather_forecast" in out.summary["error"]


def test_water_after_mcp_failure_uses_backup(monkeypatch):
    r = store.new_run(inputs(text="x"))
    summary, step = steps.keep_mcp_forecast(r, {"error": "server died"})
    assert step.status == "error" and r.forecast is None and not summary["ok"]
    monkeypatch.setattr(weather, "get_forecast_direct", lambda lat, lon: dry_forecast())
    out = run(steps.do_water(r, "mcp:x"))
    assert out.step.status == "fallback" and r.water is not None
    assert any("FALLBACK: Open-Meteo MCP failed" in w for w in r.warnings)


def test_keep_mcp_forecast_hides_hours_from_gemini(monkeypatch):
    r = store.new_run(inputs(text="x"))
    monkeypatch.setattr(weather, "normalise", lambda res, source: dry_forecast())
    summary, step = steps.keep_mcp_forecast(r, {"content": [{"type": "text", "text": "{}"}]})
    assert summary["forecast_id"] == f"mcp:{r.run_id}" and "hourly" not in summary
    assert r.forecast is not None and step.via == "mcp"


# ------------------------------------------------------------------ callbacks (guards)


def ctx(run_id: str, call_id: str = "c1"):
    return pytypes.SimpleNamespace(state={"run_id": run_id}, function_call_id=call_id)


def tool(name: str):
    return pytypes.SimpleNamespace(name=name)


def test_write_file_blocked_without_approval(tmp_path, monkeypatch):
    monkeypatch.setattr(mcp, "records_dir", lambda root=None: tmp_path)
    r = store.new_run(inputs(text="x"))
    out = advisor.before_tool(tool("write_file"), {"path": "x", "content": "y"}, ctx(r.run_id))
    assert "Not allowed" in out["error"] and r.tool_steps["c1"].status == "blocked"


def test_append_file_text_always_from_code(tmp_path, monkeypatch):
    monkeypatch.setattr(mcp, "records_dir", lambda root=None: tmp_path)
    r = store.new_run(inputs(text="x"))
    r.request = FarmerRequest(wants_leaf=True, crop="wheat")  # no photo, no weather: nothing left to check
    args = {"path": "C:/anything/else.txt", "content": "Gemini wrote this"}
    assert advisor.before_tool(tool("append_file"), args, ctx(r.run_id)) is None
    assert args["path"] == mcp.log_path() and args["content"].startswith("- 2026-11-27 18:00 PKT")
    advisor.after_tool(tool("append_file"), args, ctx(r.run_id), {"content": [], "isError": False})
    assert r.log_written and r.tool_steps["c1"].via == "mcp"
    again = advisor.before_tool(tool("append_file"), {}, ctx(r.run_id, "c2"))
    assert "already written" in again["error"]


def test_log_blocked_until_checks_are_done(tmp_path, monkeypatch):
    monkeypatch.setattr(mcp, "records_dir", lambda root=None: tmp_path)
    r = store.new_run(inputs(text="x", leaf_photo="l.jpg"))
    r.request = FarmerRequest(wants_water=True, wants_leaf=True, crop="wheat")
    out = advisor.before_tool(tool("append_file"), {}, ctx(r.run_id))
    assert "decide_water_and_spray, check_leaf" in out["error"] and r.log_line is None


def test_spray_check_blocked_when_not_asked(fakes):
    r = store.new_run(inputs(text="x", leaf_photo="l.jpg"))
    r.request = FarmerRequest(wants_leaf=True, crop="wheat")
    out = advisor.before_tool(tool("check_spray_match"), {}, ctx(r.run_id))
    assert "Not allowed" in out["error"] and r.tool_steps["c1"].status == "blocked"
    r.request.wants_spray = True
    assert advisor.before_tool(tool("check_spray_match"), {}, ctx(r.run_id, "c2")) is None


def test_after_tool_records_mcp_error(tmp_path, monkeypatch):
    monkeypatch.setattr(mcp, "records_dir", lambda root=None: tmp_path)
    r = store.new_run(inputs(text="x"))
    r.request = FarmerRequest(wants_leaf=True, crop="wheat")
    advisor.before_tool(tool("append_file"), {}, ctx(r.run_id))
    advisor.after_tool(tool("append_file"), {}, ctx(r.run_id), {"error": "boom"})
    assert not r.log_written and r.tool_steps["c1"].status == "error"


# ------------------------------------------------------------------ runner


def test_agent_crash_falls_back_to_pipeline(fakes):
    def broken_factory(w, f):
        raise RuntimeError("no model")

    res = run(runner.analyze(inputs(text="pani?"), agent_factory=broken_factory))
    assert res.mode == "pipeline" and res.reply is not None and res.water is not None and res.log_written
    assert any("FALLBACK: the agent failed" in w for w in res.warnings)
    assert res.steps[0].tool == "agent_run" and res.steps[0].status == "error"


def test_agent_timeout_falls_back_to_pipeline(fakes, monkeypatch):
    async def slow(run_state, factory):
        await asyncio.sleep(5)

    monkeypatch.setattr(runner, "run_agent", slow)
    res = run(runner.analyze(inputs(text="pani?"), timeout_s=0.2))
    assert res.mode == "pipeline" and any("longer than 0 s" in w for w in res.warnings)
    assert res.reply is not None


class ScriptedLlm(BaseLlm):
    """Fake Gemini: turn 1 understand_request, turn 2 check_leaf, turn 3 write_urdu_reply, then text.
    It never calls append_file, so the runner must notice the skipped log and use the pipeline."""

    model: str = "scripted"

    async def generate_content_async(self, llm_request, stream: bool = False) -> AsyncGenerator[LlmResponse, None]:
        n = sum(1 for c in llm_request.contents if c.role == "model")
        run_id = "scripted_run"
        plan = [[("understand_request", {"run_id": run_id})], [("check_leaf", {"run_id": run_id})],
                [("write_urdu_reply", {"run_id": run_id})]]
        if n < len(plan):
            parts = [types.Part(function_call=types.FunctionCall(name=name, args=args)) for name, args in plan[n]]
        else:
            parts = [types.Part(text="Done: understood, checked the leaf, wrote the reply.")]
        yield LlmResponse(content=types.Content(role="model", parts=parts))


def test_runner_collects_steps_from_events_and_fills_skipped_log(fakes):
    def factory(w, f):
        return LlmAgent(name=advisor.AGENT_NAME, model=ScriptedLlm(), instruction="test",
                        tools=advisor.PYTHON_TOOLS, before_tool_callback=advisor.before_tool,
                        after_tool_callback=advisor.after_tool, before_model_callback=advisor.count_model_call)

    res = run(runner.analyze(inputs(text="patta dekho", leaf_photo="l.jpg"), run_id="scripted_run",
                             agent_factory=factory))
    adk_tools = [s.tool for s in res.steps if s.by == "adk"]
    assert adk_tools == ["plan", "understand_request", "plan", "check_leaf", "plan", "write_urdu_reply", "finish"]
    assert [s.tool for s in res.steps if s.by == "pipeline"] == ["append_file"]
    assert res.mode == "pipeline" and any("skipped append_file" in w for w in res.warnings)
    assert res.leaf.verdict == "confident" and res.log_written
    assert res.gemini_calls == 4  # 4 scripted model turns; fake tools make no Gemini calls
    assert "mcp_forecast" not in fakes  # leaf-only request: no weather
