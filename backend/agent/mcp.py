"""The two MCP servers as Google ADK toolsets, plus small direct helpers.

- weather_toolset(): Open-Meteo MCP server, only the `weather_forecast` tool.
- files_toolset(): file-system MCP server, limited to FARM_RECORDS_DIR, only
  write_file / append_file / read_text_file / list_directory.

Both are ADK `McpToolset` objects over stdio (`StdioConnectionParams`), so the
boss agent (Phase 8) can hand them to Gemini as tools.

The helpers below call the same MCP tools WITHOUT a language model (no Gemini
call). The pipeline and the tests use them:
- get_forecast_mcp(lat, lon): forecast via MCP -> weather.normalise(); if MCP
  fails, falls back to the direct Open-Meteo REST call (flagged in warnings).
- append_log_mcp(line): one line appended to farm_records/log.md via MCP; if MCP
  fails, plain Python appends it (flagged in warnings).

Every call: 20 s timeout. Reads get one retry. A write is retried only when the
server never started (so the line cannot be written twice).
"""

from __future__ import annotations

import asyncio
import json
import shutil
import time
from pathlib import Path
from typing import Any, Optional

from google.adk.tools.mcp_tool import McpToolset, StdioConnectionParams
from mcp import StdioServerParameters

from backend import config
from backend.schemas import Forecast
from backend.tools import weather


class McpCallError(RuntimeError):
    """An MCP tool call failed. started=False means the server never answered."""

    def __init__(self, message: str, started: bool):
        super().__init__(message)
        self.started = started


# ------------------------------------------------------------------ toolsets


def npx_command() -> str:
    """Full path of npx (on Windows this is npx.cmd), or the bare name."""
    return shutil.which(config.NPX) or config.NPX


def records_dir(root: Optional[Path] = None) -> Path:
    """The one folder the file-system MCP may touch (created if missing)."""
    folder = Path(root or config.FARM_RECORDS_DIR).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _stdio(args: list[str]) -> StdioConnectionParams:
    return StdioConnectionParams(
        server_params=StdioServerParameters(command=npx_command(), args=args),
        timeout=config.MCP_START_TIMEOUT_S,
    )


def weather_toolset() -> McpToolset:
    """Open-Meteo MCP server, filtered to the forecast tool."""
    return McpToolset(connection_params=_stdio(config.OPEN_METEO_MCP_ARGS), tool_filter=config.MCP_WEATHER_TOOLS)


def files_toolset(root: Optional[Path] = None) -> McpToolset:
    """File-system MCP server, allowed to touch only FARM_RECORDS_DIR."""
    return McpToolset(
        connection_params=_stdio(config.FILESYSTEM_MCP_ARGS + [str(records_dir(root))]),
        tool_filter=config.MCP_FILE_TOOLS,
    )


# ------------------------------------------------------------------ arguments and results


def forecast_args(lat: float, lon: float) -> dict[str, Any]:
    """weather_forecast arguments: the same fields and units as the REST backup
    (weather.forecast_params), but lists instead of comma strings."""
    return {
        "latitude": lat,
        "longitude": lon,
        "daily": list(weather.DAILY_VARS),
        "hourly": list(weather.HOURLY_VARS),
        "timezone": config.WEATHER_TIMEZONE,
        "forecast_days": 7,
        "wind_speed_unit": "kmh",
        "precipitation_unit": "mm",
    }


def log_path(root: Optional[Path] = None) -> str:
    """Absolute path of the farm log (the file-system MCP wants absolute paths)."""
    return str(records_dir(root) / config.FARM_LOG_NAME)


def result_text(result: Any) -> str:
    """All text parts of an MCP tool result joined (dict or mcp object)."""
    if isinstance(result, dict):
        parts = result.get("content") or []
    else:
        parts = getattr(result, "content", None) or []
    texts = [p.get("text") if isinstance(p, dict) else getattr(p, "text", None) for p in parts]
    return "\n".join(t for t in texts if t)


def result_error(result: Any) -> Optional[str]:
    """Error message if the MCP result says the call failed, else None.

    ADK turns exceptions into {"error": ...}; the server itself sets isError.
    """
    if isinstance(result, dict):
        if result.get("error"):
            return str(result["error"])
        if result.get("isError"):
            return result_text(result) or "MCP tool returned isError"
        return None
    if getattr(result, "isError", False) or getattr(result, "is_error", False):
        return result_text(result) or "MCP tool returned isError"
    return None


# ------------------------------------------------------------------ direct calls (no Gemini)


async def _call_once(toolset: McpToolset, name: str, args: dict) -> Any:
    try:
        tools = await asyncio.wait_for(toolset.get_tools(), config.MCP_START_TIMEOUT_S)
    except Exception as exc:  # noqa: BLE001
        raise McpCallError(f"MCP server did not start: {type(exc).__name__}: {exc}", started=False) from exc
    tool = next((t for t in tools if t.name == name), None)
    if tool is None:
        raise McpCallError(f"MCP tool '{name}' not offered (got {[t.name for t in tools]})", started=True)
    try:
        # ADK tools normally get a ToolContext from the agent; MCP tools work without one.
        result = await asyncio.wait_for(tool.run_async(args=args, tool_context=None), config.MCP_CALL_TIMEOUT_S)
    except Exception as exc:  # noqa: BLE001
        raise McpCallError(f"MCP {name} failed: {type(exc).__name__}: {exc}", started=True) from exc
    err = result_error(result)
    if err:
        raise McpCallError(f"MCP {name} returned an error: {err[:300]}", started=True)
    return result


async def call_mcp_tool(toolset: McpToolset, name: str, args: dict, safe_to_retry: bool = True) -> Any:
    """Call one MCP tool directly. One retry (writes: only if the server never started)."""
    try:
        return await _call_once(toolset, name, args)
    except McpCallError as exc:
        if not safe_to_retry and exc.started:
            raise
        await asyncio.sleep(1)
        return await _call_once(toolset, name, args)


async def get_forecast_mcp(lat: float, lon: float, toolset: Optional[McpToolset] = None) -> tuple[Forecast, dict]:
    """7-day forecast via the Open-Meteo MCP server, normalised.

    Returns (forecast, step). On MCP failure: direct REST backup (or the saved
    sample), with a warning. step is a log entry {agent, tool, via, status, detail_en, ms}.
    """
    t0 = time.perf_counter()
    own = toolset is None
    toolset = toolset or weather_toolset()
    try:
        result = await call_mcp_tool(toolset, "weather_forecast", forecast_args(lat, lon))
        fc = weather.normalise(result, source="open-meteo-mcp")
        if not fc.days:
            raise McpCallError("MCP forecast had no daily data: " + "; ".join(fc.warnings), started=True)
        step = _step("weather_forecast", "mcp", "ok", f"Open-Meteo MCP: {len(fc.days)} days, {len(fc.hours)} hours.", t0)
        return fc, step
    except McpCallError as exc:
        fc = await asyncio.to_thread(weather.get_forecast_direct, lat, lon)
        fc.warnings.insert(0, f"FALLBACK: Open-Meteo MCP failed ({exc}); used the direct Open-Meteo REST call.")
        step = _step("weather_forecast", "python", "fallback", f"MCP failed, direct REST used (source {fc.source}).", t0)
        return fc, step
    finally:
        if own:
            await toolset.close()


async def append_log_mcp(line: str, toolset: Optional[McpToolset] = None, root: Optional[Path] = None) -> dict:
    """Append one line to farm_records/log.md via the file-system MCP.

    Fallback: plain Python append, flagged. Returns a step dict (+ 'warning' on fallback).
    """
    t0 = time.perf_counter()
    text = line.rstrip("\n") + "\n"
    own = toolset is None
    toolset = toolset or files_toolset(root)
    path = log_path(root)
    try:
        await call_mcp_tool(toolset, "append_file", {"path": path, "content": text}, safe_to_retry=False)
        return _step("append_file", "mcp", "ok", f"File-system MCP appended 1 line to {config.FARM_LOG_NAME}.", t0)
    except McpCallError as exc:
        with open(path, "a", encoding="utf-8") as f:
            f.write(text)
        step = _step("append_file", "python", "fallback", f"MCP failed, line written by plain Python to {config.FARM_LOG_NAME}.", t0)
        step["warning"] = f"FALLBACK: file-system MCP failed ({exc}); log line written directly."
        return step
    finally:
        if own:
            await toolset.close()


def _step(tool: str, via: str, status: str, detail_en: str, t0: float) -> dict:
    return {
        "agent": "weather" if tool == "weather_forecast" else "advisor",
        "tool": tool,
        "via": via,
        "status": status,
        "detail_en": detail_en,
        "ms": int((time.perf_counter() - t0) * 1000),
    }


def compact_forecast_summary(result: Any) -> dict:
    """Short summary of an MCP forecast for the language model, so Gemini does not
    have to read 168 hourly rows (keeps tokens low). Code keeps the full result."""
    fc = weather.normalise(result, source="open-meteo-mcp")
    return {
        "ok": bool(fc.days),
        "days": len(fc.days),
        "hours": len(fc.hours),
        "rain_7d_mm": round(sum(d.rain_mm or 0.0 for d in fc.days), 1),
        "note": "Full forecast kept by the app for the water and spray rules.",
        "warnings": fc.warnings,
    }


def dumps(obj: Any) -> str:
    """JSON for printing events (falls back to str)."""
    try:
        return json.dumps(obj, ensure_ascii=False, default=str)
    except Exception:  # noqa: BLE001
        return str(obj)
