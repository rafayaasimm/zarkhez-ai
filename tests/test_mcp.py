"""Tests for backend/agent/mcp.py (Phase 7). No Gemini calls.

Fake toolsets test the retry and fallback logic. The two `live` tests start the
real MCP servers with npx (skipped if npx is missing): the Open-Meteo MCP
forecast goes through weather.normalise() into water_and_spray(), and the
file-system MCP appends a line in a temporary folder.
"""

from __future__ import annotations

import asyncio
import json
import shutil

import pytest

from backend import config
from backend.agent import mcp
from backend.schemas import Forecast
from backend.tools import weather


def run(coro):
    return asyncio.run(coro)


# ------------------------------------------------------------------ fakes


def mcp_result(payload: dict, is_error: bool = False) -> dict:
    return {"content": [{"type": "text", "text": json.dumps(payload)}], "isError": is_error}


def small_forecast() -> dict:
    days = [f"2026-12-0{i}" for i in range(1, 8)]
    hours = [f"2026-12-01T{h:02d}:00" for h in range(24)]
    return {
        "latitude": 31.74, "longitude": 72.93, "timezone": "Asia/Karachi",
        "hourly_units": {"wind_speed_10m": "km/h"},
        "daily": {
            "time": days,
            "precipitation_sum": [0, 0, 0, 0, 0, 0, 0],
            "precipitation_probability_max": [0] * 7,
            "et0_fao_evapotranspiration": [2.0] * 7,
            "wind_speed_10m_max": [5.0] * 7,
            "temperature_2m_max": [22.0] * 7,
        },
        "hourly": {
            "time": hours,
            "precipitation": [0.0] * 24,
            "precipitation_probability": [0] * 24,
            "wind_speed_10m": [4.0] * 24,
        },
    }


class FakeTool:
    def __init__(self, name, results):
        self.name = name
        self.results = list(results)  # each: a result dict or an Exception
        self.calls = []

    async def run_async(self, *, args, tool_context):
        self.calls.append(args)
        r = self.results.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


class FakeToolset:
    def __init__(self, tools=(), start_error=None):
        self.tools = list(tools)
        self.start_error = start_error
        self.closed = False

    async def get_tools(self, readonly_context=None):
        if self.start_error:
            raise self.start_error
        return self.tools

    async def close(self):
        self.closed = True


# ------------------------------------------------------------------ building


def test_forecast_args_ask_for_the_same_fields_as_the_rest_backup():
    a = mcp.forecast_args(31.72, 72.98)
    rest = weather.forecast_params(31.72, 72.98)
    assert a["daily"] == rest["daily"].split(",")
    assert a["hourly"] == rest["hourly"].split(",")
    for k in ("latitude", "longitude", "timezone", "forecast_days", "wind_speed_unit", "precipitation_unit"):
        assert a[k] == rest[k]
    assert a["wind_speed_unit"] == "kmh"


def test_toolsets_use_stdio_npx_and_the_real_tool_names(tmp_path):
    w = mcp.weather_toolset()
    f = mcp.files_toolset(tmp_path)
    w_params = w._connection_params.server_params
    f_params = f._connection_params.server_params
    assert "open-meteo-mcp-server" in w_params.args
    assert "@modelcontextprotocol/server-filesystem" in f_params.args
    assert f_params.args[-1] == str(tmp_path.resolve())  # the only allowed folder
    assert w.tool_filter == ["weather_forecast"]
    assert set(f.tool_filter) == {"write_file", "append_file", "read_text_file", "list_directory"}


def test_log_path_is_absolute_inside_the_records_folder(tmp_path):
    p = mcp.log_path(tmp_path)
    assert p == str(tmp_path.resolve() / "log.md")


def test_farm_records_dir_default_when_env_is_empty():
    assert config.FARM_RECORDS_DIR.is_absolute()
    assert config.FARM_RECORDS_DIR.name  # never the empty path / current folder by accident


# ------------------------------------------------------------------ result parsing


def test_result_error_reads_adk_and_server_errors():
    assert mcp.result_error({"error": "boom"}) == "boom"
    assert "denied" in mcp.result_error(mcp_result({"msg": "access denied"}, is_error=True))
    assert mcp.result_error(mcp_result({"daily": {}})) is None


def test_result_text_joins_text_parts():
    r = {"content": [{"type": "text", "text": "a"}, {"type": "text", "text": "b"}]}
    assert mcp.result_text(r) == "a\nb"


def test_compact_summary_is_small_and_counts_rows():
    s = mcp.compact_forecast_summary(mcp_result(small_forecast()))
    assert s["ok"] is True and s["days"] == 7 and s["hours"] == 24
    assert len(json.dumps(s)) < 400


# ------------------------------------------------------------------ calls, retry, fallback


def test_mcp_forecast_is_normalised_with_mcp_source():
    tool = FakeTool("weather_forecast", [mcp_result(small_forecast())])
    ts = FakeToolset([tool])
    fc, step = run(mcp.get_forecast_mcp(31.72, 72.98, toolset=ts))
    assert fc.source == "open-meteo-mcp"
    assert len(fc.days) == 7 and len(fc.hours) == 24
    assert step["via"] == "mcp" and step["status"] == "ok" and step["tool"] == "weather_forecast"
    assert tool.calls[0] == mcp.forecast_args(31.72, 72.98)
    assert not ts.closed  # caller owns a toolset it passed in


def test_read_is_retried_once_after_a_failure():
    tool = FakeTool("weather_forecast", [RuntimeError("timeout"), mcp_result(small_forecast())])
    fc, step = run(mcp.get_forecast_mcp(31.72, 72.98, toolset=FakeToolset([tool])))
    assert len(tool.calls) == 2
    assert step["via"] == "mcp" and fc.source == "open-meteo-mcp"


def test_mcp_failure_falls_back_to_direct_rest_and_is_flagged(monkeypatch):
    monkeypatch.setattr(weather, "get_forecast_direct", lambda lat, lon: Forecast(source="open-meteo-rest"))
    ts = FakeToolset(start_error=RuntimeError("npx not found"))
    fc, step = run(mcp.get_forecast_mcp(31.72, 72.98, toolset=ts))
    assert fc.source == "open-meteo-rest"
    assert fc.warnings[0].startswith("FALLBACK: Open-Meteo MCP failed")
    assert step["via"] == "python" and step["status"] == "fallback"


def test_mcp_error_result_also_falls_back(monkeypatch):
    monkeypatch.setattr(weather, "get_forecast_direct", lambda lat, lon: Forecast(source="open-meteo-rest"))
    bad = mcp_result({"error": "bad request"}, is_error=True)
    tool = FakeTool("weather_forecast", [bad, bad])
    fc, step = run(mcp.get_forecast_mcp(31.72, 72.98, toolset=FakeToolset([tool])))
    assert step["status"] == "fallback" and len(tool.calls) == 2


def test_empty_mcp_forecast_falls_back(monkeypatch):
    monkeypatch.setattr(weather, "get_forecast_direct", lambda lat, lon: Forecast(source="open-meteo-rest"))
    tool = FakeTool("weather_forecast", [mcp_result({"latitude": 1}), mcp_result({"latitude": 1})])
    fc, step = run(mcp.get_forecast_mcp(31.72, 72.98, toolset=FakeToolset([tool])))
    assert step["status"] == "fallback"


def test_log_line_appended_via_mcp(tmp_path):
    tool = FakeTool("append_file", [mcp_result({"ok": True})])
    step = run(mcp.append_log_mcp("hello", toolset=FakeToolset([tool]), root=tmp_path))
    assert step["via"] == "mcp" and step["status"] == "ok"
    assert tool.calls == [{"path": str(tmp_path.resolve() / "log.md"), "content": "hello\n"}]


def test_failed_write_is_not_retried_and_falls_back_to_python(tmp_path):
    tool = FakeTool("append_file", [RuntimeError("timeout"), mcp_result({"ok": True})])
    step = run(mcp.append_log_mcp("line one", toolset=FakeToolset([tool]), root=tmp_path))
    assert len(tool.calls) == 1  # never risk writing the line twice
    assert step["status"] == "fallback" and step["warning"].startswith("FALLBACK")
    assert (tmp_path / "log.md").read_text(encoding="utf-8") == "line one\n"


def test_write_retried_when_server_never_started(tmp_path):
    class FlakyStart(FakeToolset):
        n = 0

        async def get_tools(self, readonly_context=None):
            FlakyStart.n += 1
            if FlakyStart.n == 1:
                raise RuntimeError("start failed")
            return self.tools

    tool = FakeTool("append_file", [mcp_result({"ok": True})])
    step = run(mcp.append_log_mcp("x", toolset=FlakyStart([tool]), root=tmp_path))
    assert step["via"] == "mcp" and len(tool.calls) == 1


def test_missing_tool_name_is_an_error(tmp_path):
    step = run(mcp.append_log_mcp("x", toolset=FakeToolset([FakeTool("write_file", [])]), root=tmp_path))
    assert step["status"] == "fallback"


# ------------------------------------------------------------------ live MCP servers (no Gemini)

needs_npx = pytest.mark.skipif(shutil.which(config.NPX) is None, reason="npx not on PATH")


@needs_npx
def test_live_open_meteo_mcp_forecast_feeds_water_and_spray():
    fc, step = run(mcp.get_forecast_mcp(*config.LOCATIONS["chiniot"]))
    if step["status"] != "ok":
        pytest.skip(f"Open-Meteo MCP not reachable: {fc.warnings[:1]}")
    assert fc.source == "open-meteo-mcp"
    assert len(fc.days) == 7 and len(fc.hours) == 168
    assert all(d.et0_mm is not None for d in fc.days)
    res = weather.water_and_spray(fc, "wheat", "tillering")
    assert res.source == "open-meteo-mcp"
    assert res.decision in ("wait", "water_within_2_days", "no_water_needed")
    assert res.crop_use_7d_mm > 0


@needs_npx
def test_live_filesystem_mcp_appends_inside_its_folder(tmp_path):
    first = run(mcp.append_log_mcp("first", root=tmp_path))
    second = run(mcp.append_log_mcp("second", root=tmp_path))
    assert first["via"] == "mcp" and second["via"] == "mcp", (first, second)
    assert (tmp_path / "log.md").read_text(encoding="utf-8") == "first\nsecond\n"
