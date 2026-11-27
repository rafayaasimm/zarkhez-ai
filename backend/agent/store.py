"""Run store: everything one farmer request needs, kept by run_id.

The agent's Python tools only get a run_id (CLAUDE.md / PROMPTS.md Phase 8:
"tools read uploads by run_id"). The uploads (paths), the module results and
the step log all live in a RunState here, so Gemini never has to carry
photos, the 168-hour forecast or numbers between tools.

In-memory only (one process). The API (backend/main.py) saves the uploads under files/<run_id>/
and the finished response as files/<run_id>/run.json.
"""

from __future__ import annotations

import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Optional

from backend.schemas import (BottleInfo, FarmerRequest, Forecast, LeafResult, Reply, RunInputs,
                             SprayResult, Step, WaterResult)
from backend.tools import weather

RUN_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


@dataclass
class RunState:
    """Inputs, results and the step log of one run."""

    run_id: str
    inputs: RunInputs
    request: Optional[FarmerRequest] = None
    forecast: Optional[Forecast] = None
    forecast_error: Optional[str] = None  # set when the agent's MCP forecast call failed
    water: Optional[WaterResult] = None
    leaf: Optional[LeafResult] = None
    leaf_marked_path: Optional[str] = None
    bottle: Optional[BottleInfo] = None
    spray: Optional[SprayResult] = None
    reply: Optional[Reply] = None
    audio_path: Optional[str] = None
    log_line: Optional[str] = None
    log_written: bool = False
    report_text: Optional[str] = None
    report_path: Optional[str] = None
    steps: list[Step] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    # Agent bookkeeping: function_call_id -> step built by the tool / callback.
    tool_steps: dict[str, Step] = field(default_factory=dict)
    tool_started: dict[str, float] = field(default_factory=dict)
    agent_model_calls: int = 0  # Gemini requests made by the advisor itself (planning turns)

    def now(self) -> datetime:
        """Local Pakistan time of this run (naive), fixed by inputs.now in tests."""
        if self.inputs.now:
            return datetime.fromisoformat(self.inputs.now)
        return datetime.now(weather.PKT).replace(tzinfo=None, second=0, microsecond=0)

    def warn(self, text: str) -> None:
        """Add a warning once."""
        if text and text not in self.warnings:
            self.warnings.append(text)

    def needs_weather(self) -> bool:
        """Weather is needed for water questions and for the spray time."""
        r = self.request
        return bool(r and (r.wants_water or r.wants_spray))

    def missing_steps(self) -> list[str]:
        """Required steps that have no result yet (plain-code check, in plan order)."""
        if self.request is None:
            return ["understand_request"]
        missing = []
        if self.needs_weather() and self.water is None:
            missing.append("decide_water_and_spray")
        if self.inputs.leaf_photo and self.leaf is None:
            missing.append("check_leaf")
        if self.inputs.bottle_photo and self.bottle is None:
            missing.append("check_bottle")
        if self.needs_spray_check() and self.spray is None:
            missing.append("check_spray_match")
        if not self.log_written:
            missing.append("append_file")
        if self.inputs.report_approved and not self.report_path:
            missing.append("write_file")
        if self.reply is None:
            missing.append("write_urdu_reply")
        return missing

    def needs_spray_check(self) -> bool:
        """The spray check runs when there is a bottle photo or the farmer asked about spraying."""
        r = self.request
        return bool(self.inputs.bottle_photo or (r and r.wants_spray))


RUNS: dict[str, RunState] = {}


def new_run(inputs: RunInputs, run_id: Optional[str] = None) -> RunState:
    """Create and store a run. run_id: letters, digits, _ and - only."""
    run_id = run_id or uuid.uuid4().hex[:12]
    if not RUN_ID_RE.match(run_id):
        raise ValueError(f"bad run_id {run_id!r}")
    run = RunState(run_id=run_id, inputs=inputs)
    RUNS[run_id] = run
    return run


def get_run(run_id: str) -> Optional[RunState]:
    """The stored run, or None."""
    return RUNS.get(run_id)


def plain(obj: Any) -> Any:
    """Pydantic model -> dict (for summaries)."""
    return obj.model_dump() if hasattr(obj, "model_dump") else obj
