"""Smoke test, Phase 7: both MCP servers inside Google ADK.

    python -m backend.scripts.smoke_mcp            # part A + part B (Gemini)
    python -m backend.scripts.smoke_mcp --no-agent # part A only (no Gemini call)

Part A (no Gemini): the ADK McpToolsets called directly. Chiniot forecast via
  the Open-Meteo MCP -> weather.normalise() -> water_and_spray() for wheat and
  rice, and one line appended to farm_records/log.md via the file-system MCP.
Part B (Gemini, GEMINI_MODEL): a tiny ADK test agent with both toolsets. Gemini
  chooses the tool calls: (a) weather_forecast for Chiniot, (b) append_file to
  log.md. Every ADK event is printed. The full forecast stays with the code
  (after_tool_callback); Gemini only sees a short summary, which keeps tokens low.
  The forecast the agent fetched is then run through normalise() -> water_and_spray().
"""

from __future__ import annotations

import asyncio
import sys
import time
from datetime import datetime

from google.adk.agents import LlmAgent
from google.adk.runners import InMemoryRunner
from google.genai import types

from backend import config
from backend.agent import mcp
from backend.tools import weather

LAT, LON = config.LOCATIONS["chiniot"]


def show_water(fc, label: str) -> None:
    """Run the Phase 3 rules on a forecast and print the result."""
    print(f"\n  forecast: source={fc.source}, {len(fc.days)} days, {len(fc.hours)} hours, "
          f"grid {fc.latitude},{fc.longitude}, first day {fc.days[0].date if fc.days else '-'}")
    if fc.warnings:
        print(f"  forecast warnings: {fc.warnings}")
    for crop, stage in (("wheat", "tillering"), ("rice", "tillering")):
        res = weather.water_and_spray(fc, crop, stage)
        sw = res.spray_window
        print(f"  [{label}] {crop} {stage}: decision={res.decision} | crop use 7d {res.crop_use_7d_mm} mm, "
              f"rain 3d {res.rain_3d_mm} mm, rain 7d {res.rain_7d_mm} mm, net {res.net_mm} mm")
        print(f"      reason: {res.reason_en}")
        print(f"      spray window: ok={sw.ok} start={sw.start} | {sw.reason_en}")
        if res.warnings:
            print(f"      warnings: {res.warnings}")


async def part_a() -> None:
    print("=" * 78)
    print("PART A: ADK McpToolsets called directly (no Gemini)")
    print("=" * 78)
    fc, step = await mcp.get_forecast_mcp(LAT, LON)
    print(f"  step: {mcp.dumps(step)}")
    show_water(fc, "A")
    now = datetime.now(weather.PKT).strftime("%Y-%m-%d %H:%M")
    step = await mcp.append_log_mcp(f"- {now} PKT | TEST (Phase 7 smoke, direct) | Chiniot forecast read via Open-Meteo MCP")
    print(f"  step: {mcp.dumps(step)}")


def short(obj, n: int = 400) -> str:
    s = mcp.dumps(obj)
    return s if len(s) <= n else s[:n] + f"... ({len(s)} chars)"


async def part_b() -> int:
    print("\n" + "=" * 78)
    print(f"PART B: tiny ADK test agent, model {config.GEMINI_MODEL}")
    print("=" * 78)
    kept: dict = {}
    model_calls = {"n": 0}

    def count_model_call(callback_context, llm_request):
        model_calls["n"] += 1
        return None

    def keep_forecast(tool, args, tool_context, tool_response):
        """Keep the full MCP forecast for the code; give Gemini a short summary."""
        if tool.name == "weather_forecast" and not mcp.result_error(tool_response):
            kept["forecast"] = tool_response
            kept["args"] = args
            return mcp.compact_forecast_summary(tool_response)
        return None

    now = datetime.now(weather.PKT).strftime("%Y-%m-%d %H:%M")
    line = f"- {now} PKT | TEST (Phase 7 smoke, ADK agent) | Chiniot forecast read via Open-Meteo MCP"
    args = mcp.forecast_args(LAT, LON)
    weather_ts, files_ts = mcp.weather_toolset(), mcp.files_toolset()
    agent = LlmAgent(
        name="mcp_test_agent",
        model=config.GEMINI_MODEL,
        description="Phase 7 test: uses the two MCP servers.",
        instruction=(
            "You are a test agent. Do exactly these two tool calls, one after the other, then stop.\n"
            f"1. Call weather_forecast with exactly these arguments: {mcp.dumps(args)}\n"
            f"2. When it returns, call append_file with path {mcp.dumps(mcp.log_path())} and content "
            f"{mcp.dumps(line + chr(10))}\n"
            "3. Then answer with one short English sentence saying what you did. Do not call any other tool."
        ),
        tools=[weather_ts, files_ts],
        before_model_callback=count_model_call,
        after_tool_callback=keep_forecast,
        generate_content_config=types.GenerateContentConfig(temperature=0),
    )
    runner = InMemoryRunner(agent=agent, app_name="zarkhez_mcp_test")
    session = await runner.session_service.create_session(app_name="zarkhez_mcp_test", user_id="smoke")
    msg = types.Content(role="user", parts=[types.Part(text="Run the test: get the Chiniot forecast and log it.")])

    called: list[str] = []
    t0 = time.perf_counter()
    n = 0
    try:
        async for ev in runner.run_async(user_id="smoke", session_id=session.id, new_message=msg):
            n += 1
            ms = int((time.perf_counter() - t0) * 1000)
            print(f"\n--- event {n} | +{ms} ms | author={ev.author} | final={ev.is_final_response()}")
            if ev.error_code or ev.error_message:
                print(f"  ERROR: {ev.error_code} {ev.error_message}")
            for p in (ev.content.parts if ev.content and ev.content.parts else []):
                if p.function_call:
                    called.append(p.function_call.name)
                    print(f"  function_call     : {p.function_call.name}({short(p.function_call.args)})")
                elif p.function_response:
                    print(f"  function_response : {p.function_response.name} -> {short(p.function_response.response)}")
                elif p.text:
                    print(f"  text              : {p.text.strip()}")
    except Exception as exc:  # noqa: BLE001
        print(f"\nAGENT FAILED: {type(exc).__name__}: {exc}")
    finally:
        await weather_ts.close()
        await files_ts.close()
    total = int((time.perf_counter() - t0) * 1000)

    print("\n" + "-" * 78)
    print(f"events: {n}, total {total} ms, Gemini model calls: {model_calls['n']}")
    print(f"tools called by the agent, in order: {called}")
    for name in ("weather_forecast", "append_file"):
        print(f"  {name:17s}: {'CALLED via MCP' if name in called else 'NOT CALLED'}")
    if "forecast" in kept:
        print(f"  MCP forecast kept by code: {len(mcp.result_text(kept['forecast']))} chars of JSON")
        show_water(weather.normalise(kept["forecast"], source="open-meteo-mcp"), "B, agent's MCP forecast")
    else:
        print("  no forecast kept from the agent run")
    ok = "weather_forecast" in called and "append_file" in called and "forecast" in kept
    return 0 if ok else 1


async def main() -> int:
    await part_a()
    rc = 0
    if "--no-agent" not in sys.argv:
        rc = await part_b()
    log = mcp.log_path()
    print("\n" + "=" * 78)
    print(f"{log} now:")
    with open(log, encoding="utf-8") as f:
        print(f.read().rstrip())
    return rc


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
