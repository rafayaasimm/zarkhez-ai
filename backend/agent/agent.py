"""The boss agent 'zarkhez_advisor' (Google ADK + Gemini) and its tools.

Golden rule: Gemini understands and plans; plain code decides.
The advisor only chooses WHICH tools to call and in what order:
- Open-Meteo MCP toolset (weather_forecast) and file-system MCP toolset
  (append_file for the farm log, write_file for an approved report), Phase 7.
  Order asked by the user: understand -> checks -> decisions -> log (+ report)
  -> write_urdu_reply last. So the log line holds the decisions, not the reply text.
- Python tools that read the uploads by run_id (backend/agent/steps.py does
  the work): understand_request, decide_water_and_spray, check_leaf,
  check_bottle, check_spray_match, write_urdu_reply.

Callbacks (plain code, not Gemini):
- before_tool_callback: times every call; guards the file-system MCP: the log
  line and the report text always come from code (Gemini cannot change them),
  only log.md / this run's report may be written, a report only when the farmer
  approved, and the log only once.
- after_tool_callback: keeps the full MCP forecast in the run store and gives
  Gemini a short summary + forecast_id (saves tokens, keeps the maths in code);
  turns every tool result into a step-log line.
- before_model_callback: counts Gemini calls.
"""

from __future__ import annotations

import time
from typing import Any, Awaitable, Callable, Optional

from google.adk.agents import LlmAgent
from google.adk.tools import ToolContext
from google.genai import types

from backend import config
from backend.agent import mcp, steps
from backend.agent.store import RunState, get_run
from backend.schemas import Step

AGENT_NAME = "zarkhez_advisor"
MCP_TOOLS = {"weather_forecast", "append_file", "write_file", "read_text_file", "list_directory"}

INSTRUCTION = """You are Zarkhez Advisor, the planner of a farm assistant for small wheat and rice farmers near
Chiniot and Faisalabad, Pakistan. You choose and order the tool calls. You NEVER do any maths, weather, water,
disease or spray judgement yourself: plain Python tools decide everything and you pass their results on.
The user message gives the run_id; pass it to every Python tool.

Follow this plan:
1. First call understand_request. It says what the farmer wants (wants_water, wants_leaf, wants_spray), which
   photos exist (has_leaf_photo, has_bottle_photo), and gives weather_args, log_path and report_approved.
2. Then call, all in ONE turn, only the tools this request needs:
   - weather_forecast (Open-Meteo MCP) with exactly weather_args: ONLY if wants_water or wants_spray is true.
   - check_leaf: ONLY if has_leaf_photo is true.
   - check_bottle: ONLY if has_bottle_photo is true.
   If none of them is needed, go to step 4.
3. Then, all in ONE turn:
   - decide_water_and_spray with forecast_json = the forecast_id from weather_forecast: only if you called
     weather_forecast (also when it failed; the app has a backup).
   - check_spray_match: only if has_bottle_photo is true or wants_spray is true.
4. Record keeping, in ONE turn: always call append_file (file-system MCP) once with path = log_path and
   content "log" (the app fills in the log line). Only if report_approved is true, also call write_file with
   path = report_path and content "report" (the app fills in the report). Never write a report otherwise.
5. Finish by calling write_urdu_reply. It writes the farmer's Urdu reply and voice note.
6. Then answer with one short English sentence saying which tools you used. Do not call any other tool.
If a tool returns an error, do not invent its result and do not retry it more than once; carry on with the plan.
Never give a dose or quantity of any chemical."""


# ------------------------------------------------------------------ helpers


def run_of(tool_context: Any) -> Optional[RunState]:
    """The run this agent session belongs to (session state holds run_id)."""
    try:
        return get_run(tool_context.state.get("run_id"))
    except Exception:  # noqa: BLE001
        return None


async def _call(run_id: str, tool_context: ToolContext, fn: Callable[[RunState], Awaitable[steps.Outcome]],
                *extra: Any) -> dict:
    """Run one shared step for the agent and keep its step-log line for the runner."""
    run = run_of(tool_context) or get_run(run_id)
    if run is None:
        return {"error": f"unknown run_id {run_id!r}"}
    out = await fn(run, *extra)
    if run_id != run.run_id:
        out.step.detail_en += f" (agent passed run_id {run_id!r}; used the session's run)"
    run.tool_steps[tool_context.function_call_id] = out.step
    return out.summary


# ------------------------------------------------------------------ Python tools (Gemini sees the docstrings)


async def understand_request(run_id: str, tool_context: ToolContext) -> dict:
    """Listener: understand the farmer's voice note or text. Always call this first.

    Returns crop, stage, wants_water, wants_leaf, wants_spray, has_leaf_photo,
    has_bottle_photo, summary_en and weather_args (the exact arguments for weather_forecast).
    """
    return await _call(run_id, tool_context, steps.do_understand)


async def decide_water_and_spray(run_id: str, forecast_json: str, tool_context: ToolContext) -> dict:
    """Weather & water: decide water-or-wait (FAO-56) and the safe spray window, in plain Python.

    forecast_json: the forecast_id returned by weather_forecast (the app keeps the full forecast).
    Returns decision, reason_en and spray_window.
    """
    return await _call(run_id, tool_context, steps.do_water, forecast_json)


async def check_leaf(run_id: str, tool_context: ToolContext) -> dict:
    """Leaf check: trained disease model + damage measure + Gemini second opinion on the leaf photo.

    Only call when has_leaf_photo is true. Returns verdict (confident, not_sure, retake, healthy),
    label, category and reason_en.
    """
    return await _call(run_id, tool_context, steps.do_leaf)


async def check_bottle(run_id: str, tool_context: ToolContext) -> dict:
    """Spray check part 1: read the spray-bottle label photo (product name and type).

    Only call when has_bottle_photo is true. Returns product_name, product_type, label_readable.
    """
    return await _call(run_id, tool_context, steps.do_bottle)


async def check_spray_match(run_id: str, tool_context: ToolContext) -> dict:
    """Spray check part 2: is the bottle the right TYPE of product for the leaf problem? (rule table)

    Call after check_leaf and check_bottle. Returns verdict (match, wrong_type, not_needed,
    need_bottle, ask_officer) and reason_en.
    """
    return await _call(run_id, tool_context, steps.do_spray)


async def write_urdu_reply(run_id: str, tool_context: ToolContext) -> dict:
    """Advisor: write the short Urdu reply and its voice note from the decided facts.

    Call this LAST, after all checks and the farm log. Returns urdu, english, voice_note.
    """
    return await _call(run_id, tool_context, steps.do_reply)


PYTHON_TOOLS = [understand_request, decide_water_and_spray, check_leaf, check_bottle, check_spray_match,
                write_urdu_reply]


# ------------------------------------------------------------------ callbacks


def _block(run: RunState, tool_context: ToolContext, tool: str, why: str, via: str = "mcp") -> dict:
    run.tool_steps[tool_context.function_call_id] = Step(agent="advisor", tool=tool, via=via, status="blocked",
                                                         detail_en=f"Blocked by app rule: {why}")
    return {"error": f"Not allowed: {why}"}


def before_tool(tool, args: dict, tool_context: ToolContext) -> Optional[dict]:
    """Time the call; guard the file-system MCP (plain-code safety rules)."""
    run = run_of(tool_context)
    if run is None:
        return None
    run.tool_started[tool_context.function_call_id] = time.perf_counter()
    if tool.name == "check_spray_match" and run.request is not None and not run.needs_spray_check():
        return _block(run, tool_context, "check_spray_match",
                      "no bottle photo and the farmer did not ask about spraying.", via="python")
    if tool.name == "append_file":
        if run.log_written:
            return _block(run, tool_context, "append_file", "the farm log line for this run is already written.")
        pending = [m for m in run.missing_steps() if m not in ("append_file", "write_file", "write_urdu_reply")]
        if pending:
            return _block(run, tool_context, "append_file",
                          f"finish the checks first ({', '.join(pending)}); then write the log.")
        run.log_line = steps.build_log_line(run)
        args["path"], args["content"] = mcp.log_path(), run.log_line + "\n"  # text always from code
    elif tool.name == "write_file":
        if not run.inputs.report_approved:
            return _block(run, tool_context, "write_file", "the farmer did not approve a report.")
        pending = [m for m in run.missing_steps() if m not in ("append_file", "write_file", "write_urdu_reply")]
        if pending:
            return _block(run, tool_context, "write_file", f"finish the checks first ({', '.join(pending)}).")
        run.report_text = steps.build_report(run)
        args["path"], args["content"] = steps.report_path(run), run.report_text
    return None


def after_tool(tool, args: dict, tool_context: ToolContext, tool_response: Any) -> Optional[dict]:
    """Turn the result into a step-log line; keep the MCP forecast in code."""
    run = run_of(tool_context)
    if run is None:
        return None
    cid = tool_context.function_call_id
    t0 = run.tool_started.pop(cid, None)
    ms = int((time.perf_counter() - t0) * 1000) if t0 else 0
    existing = run.tool_steps.get(cid)
    if existing is not None:  # Python tool or a blocked call: the step is already built
        existing.ms = existing.ms or ms
        return None
    new_response = None
    if tool.name == "weather_forecast":
        new_response, step = steps.keep_mcp_forecast(run, tool_response)
    elif tool.name in ("append_file", "write_file"):
        err = mcp.result_error(tool_response)
        what = config.FARM_LOG_NAME if tool.name == "append_file" else "the report"
        if err:
            step = Step(agent="advisor", tool=tool.name, via="mcp", status="error", detail_en=err[:300])
        else:
            step = Step(agent="advisor", tool=tool.name, via="mcp",
                        detail_en=f"File-system MCP wrote {what} (text from app code).")
            if tool.name == "append_file":
                run.log_written = True
            else:
                run.report_path = steps.report_path(run)
    else:
        err = mcp.result_error(tool_response) if isinstance(tool_response, dict) else None
        step = Step(agent="advisor", tool=tool.name, via="mcp" if tool.name in MCP_TOOLS else "python",
                    status="error" if err else "ok", detail_en=(err or "Tool called.")[:300])
    step.ms = ms
    run.tool_steps[cid] = step
    return new_response


def count_model_call(callback_context, llm_request) -> None:
    """Count every Gemini request the advisor makes."""
    run = get_run(callback_context.state.get("run_id"))
    if run is not None:
        run.agent_model_calls += 1
    return None


# ------------------------------------------------------------------ the agent


def build_agent(weather_ts=None, files_ts=None) -> LlmAgent:
    """The advisor with both MCP toolsets and the six Python tools."""
    return LlmAgent(
        name=AGENT_NAME,
        model=config.GEMINI_MODEL,
        description="Boss agent: plans, picks helpers, joins results, applies safety rules, writes the reply.",
        instruction=INSTRUCTION,
        tools=[weather_ts or mcp.weather_toolset(), files_ts or mcp.files_toolset(), *PYTHON_TOOLS],
        before_tool_callback=before_tool,
        after_tool_callback=after_tool,
        before_model_callback=count_model_call,
        generate_content_config=types.GenerateContentConfig(temperature=0),
    )
