"""Fixed-order pipeline: the same steps as the boss agent, without Gemini planning.

Used as the fallback when the agent errors, times out (60 s) or skips a
required step (backend/agent/runner.py). Order:

  understand -> forecast (Open-Meteo MCP, direct) + water rule -> leaf check
  -> bottle -> spray check -> Urdu reply + voice -> farm log (file-system MCP)
  -> report (only if the farmer approved)

only_missing=True (the fallback case) keeps everything the agent already got
right and runs only what is missing; if anything new was decided, the reply
is written again so it matches the facts. Every step it runs is logged with
by="pipeline".
"""

from __future__ import annotations

from backend.agent import steps
from backend.agent.store import RunState


def _add(run: RunState, out: steps.Outcome) -> bool:
    """Log a pipeline step; True when it worked (ok or flagged fallback)."""
    out.step.by = "pipeline"
    run.steps.append(out.step)
    return out.step.status in ("ok", "fallback")


async def run_pipeline(run: RunState, only_missing: bool = False) -> list[str]:
    """Run the steps in fixed order. Returns the names of the steps it ran."""
    ran: list[str] = []

    async def go(name: str, coro_fn) -> None:
        ran.append(name)
        _add(run, await coro_fn(run))

    if not (only_missing and run.request):
        await go("understand_request", steps.do_understand)
    if run.needs_weather() and not (only_missing and run.water):
        if not run.forecast:
            await go("weather_forecast", steps.do_forecast_direct)
        await go("decide_water_and_spray", steps.do_water)
    if run.inputs.leaf_photo and not (only_missing and run.leaf):
        await go("check_leaf", steps.do_leaf)
    if run.inputs.bottle_photo and not (only_missing and run.bottle):
        await go("check_bottle", steps.do_bottle)
    if run.needs_spray_check() and (not (only_missing and run.spray) or {"check_leaf", "check_bottle"} & set(ran)):
        await go("check_spray_match", steps.do_spray)
    decided_again = any(n != "weather_forecast" for n in ran)
    if not (only_missing and run.reply) or decided_again:
        await go("write_urdu_reply", steps.do_reply)
    if not run.log_written:
        await go("append_file", steps.do_log_direct)
    if run.inputs.report_approved and not run.report_path:
        await go("write_file", steps.do_report_direct)
    return ran
