"""Run the boss agent for one farmer request and build the AnalyzeResponse.

analyze(inputs):
1. Creates a run (backend/agent/store.py) holding the uploads.
2. Runs 'zarkhez_advisor' with ADK Runner + InMemorySessionService (session
   state = {"run_id": ...}). Every event is read: each model turn that chose
   tools becomes a 'plan' step (which tools Gemini picked, in parallel or not),
   each tool result becomes a step {agent, tool, via, status, detail_en, ms}.
3. Checks in plain code that every REQUIRED step happened (understand; weather
   + water rule for water/spray questions; leaf check if a leaf photo; bottle +
   spray check if a bottle photo; reply; farm log; report if approved).
4. If the agent raised, timed out (AGENT_TIMEOUT_S = 60 s) or skipped a
   required step: the fixed pipeline (backend/pipeline.py) runs the missing
   steps, mode = "pipeline", and a FALLBACK warning says why.
"""

from __future__ import annotations

import asyncio
import time
from pathlib import Path
from typing import Optional

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from backend import config, gemini
from backend.agent import mcp
from backend.agent.agent import AGENT_NAME, build_agent
from backend.agent.store import RunState, new_run
from backend.pipeline import run_pipeline
from backend.schemas import AnalyzeResponse, RunInputs, Step

CLOSE_TIMEOUT_S = 10


def required_missing(run: RunState) -> list[str]:
    """Names of required steps that have no result yet (see RunState.missing_steps)."""
    return run.missing_steps()


async def _close(ts) -> None:
    try:
        await asyncio.wait_for(ts.close(), CLOSE_TIMEOUT_S)
    except Exception:  # noqa: BLE001 - closing a dead MCP server must not hide the real result
        pass


async def run_agent(run: RunState, agent_factory=build_agent) -> None:
    """Run the ADK advisor for this run; steps are appended to run.steps."""
    weather_ts, files_ts = mcp.weather_toolset(), mcp.files_toolset()
    try:
        agent = agent_factory(weather_ts, files_ts)
        sessions = InMemorySessionService()
        runner = Runner(agent=agent, app_name=config.APP_NAME, session_service=sessions)
        session = await sessions.create_session(app_name=config.APP_NAME, user_id="farmer",
                                                state={"run_id": run.run_id})
        msg = types.Content(role="user", parts=[types.Part(
            text=f"New farmer request. run_id: {run.run_id}. Plan and run the tools.")])
        t_turn = time.perf_counter()
        async for ev in runner.run_async(user_id="farmer", session_id=session.id, new_message=msg):
            if ev.error_code or ev.error_message:
                raise RuntimeError(f"agent event error: {ev.error_code} {ev.error_message}")
            parts = ev.content.parts if ev.content and ev.content.parts else []
            calls = [p.function_call for p in parts if p.function_call]
            if calls and ev.author == AGENT_NAME:
                names = [c.name for c in calls]
                how = "in parallel" if len(names) > 1 else "next"
                run.steps.append(Step(agent="advisor", tool="plan", via="gemini", by="adk",
                                      ms=int((time.perf_counter() - t_turn) * 1000),
                                      detail_en=f"Advisor chose {how}: {', '.join(names)}."))
            for p in parts:
                fr = p.function_response
                if fr:
                    step = run.tool_steps.pop(fr.id, None) or Step(
                        agent="advisor", tool=fr.name or "?", via="python", status="error",
                        detail_en="Tool answered but no step was recorded.")
                    step.by = "adk"
                    run.steps.append(step)
            texts = [p.text.strip() for p in parts if p.text and p.text.strip() and not getattr(p, "thought", False)]
            if texts and not calls and ev.author == AGENT_NAME and ev.is_final_response():
                run.steps.append(Step(agent="advisor", tool="finish", via="gemini", by="adk",
                                      ms=int((time.perf_counter() - t_turn) * 1000),
                                      detail_en=" ".join(texts)[:300]))
            if calls or any(p.function_response for p in parts):
                t_turn = time.perf_counter()
    finally:
        await _close(weather_ts)
        await _close(files_ts)


def _url(path: Optional[str]) -> Optional[str]:
    """files/<run_id>/x.mp3 -> /files/<run_id>/x.mp3 (served by the API in Phase 9)."""
    if not path:
        return None
    p = Path(path)
    try:
        return "/files/" + p.resolve().relative_to(config.FILES_DIR.resolve()).as_posix()
    except ValueError:
        return None


def build_response(run: RunState, mode: str, gemini_calls: int) -> AnalyzeResponse:
    """Collect the run's results into the API response (section 5.11)."""
    return AnalyzeResponse(
        run_id=run.run_id, request=run.request, water=run.water, leaf=run.leaf, bottle=run.bottle,
        spray=run.spray, reply=run.reply, audio_url=_url(run.audio_path), leaf_marked_url=_url(run.leaf_marked_path),
        log_written=run.log_written, report_path=run.report_path, steps=run.steps, mode=mode,
        gemini_calls=gemini_calls, warnings=run.warnings,
    )


async def analyze(inputs: RunInputs, run_id: Optional[str] = None, use_agent: bool = True,
                  timeout_s: float = config.AGENT_TIMEOUT_S, agent_factory=build_agent) -> AnalyzeResponse:
    """One full run: boss agent first, fixed pipeline for anything it did not finish. Never raises."""
    run = new_run(inputs, run_id)
    g0 = gemini.call_count
    mode = "adk"
    failed = None
    if use_agent:
        t0 = time.perf_counter()
        try:
            await asyncio.wait_for(run_agent(run, agent_factory), timeout_s)
        except asyncio.TimeoutError:
            failed = f"the agent took longer than {timeout_s:.0f} s"
        except Exception as exc:  # noqa: BLE001
            failed = f"the agent failed ({type(exc).__name__}: {' '.join(str(exc).split())[:200]})"
        if failed:
            run.steps.append(Step(agent="advisor", tool="agent_run", via="gemini", status="error", by="app",
                                  ms=int((time.perf_counter() - t0) * 1000), detail_en=failed[:300]))
    else:
        failed = "the agent was switched off"
    missing = required_missing(run)
    if failed or missing:
        why = failed or f"the agent skipped {', '.join(missing)}"
        ran = await run_pipeline(run, only_missing=True)
        run.warn(f"FALLBACK: {why}; the fixed pipeline ran: {', '.join(ran) or 'nothing'}.")
        mode = "pipeline"
    left = required_missing(run)
    if left:
        run.warn(f"Not finished even after the pipeline: {', '.join(left)}.")
    return build_response(run, mode, gemini.call_count - g0 + run.agent_model_calls)
