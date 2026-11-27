"""Tests for backend/tools/weather.py. No network: synthetic forecasts + the saved sample."""

from __future__ import annotations

import json
from datetime import datetime, timedelta

import pytest

from backend import config
from backend.schemas import DayWeather, Forecast, HourWeather
from backend.tools import weather

NOW = datetime(2026, 12, 1, 5, 0)  # 05:00 local, before the first allowed spray hour


def make_forecast(rain=(0,) * 7, et0=(4.0,) * 7, wind=5.0, hour_rain=0.0, hour_prob=0.0, hour_wind=None):
    """A 7-day forecast starting 2026-12-01 with hourly rows for 7 days."""
    days = [
        DayWeather(date=f"2026-12-{i + 1:02d}", rain_mm=rain[i], rain_prob=0, et0_mm=et0[i], wind_max_kmh=wind, tmax_c=25)
        for i in range(7)
    ]
    start = datetime(2026, 12, 1, 0, 0)
    hours = []
    for k in range(7 * 24):
        t = start + timedelta(hours=k)
        w = hour_wind(t) if hour_wind else wind
        hours.append(HourWeather(time=t.strftime("%Y-%m-%dT%H:%M"), rain_mm=hour_rain, rain_prob=hour_prob, wind_kmh=w))
    return Forecast(source="test", days=days, hours=hours)


# ------------------------------------------------------------------ water rule


def test_rain_coming_means_wait_and_names_first_rain_day():
    fc = make_forecast(rain=(0, 1.0, 6.0, 0, 0, 0, 0))
    res = weather.water_and_spray(fc, "wheat", "tillering", now=NOW)
    assert res.decision == "wait"
    assert res.rain_3d_mm == 7.0
    assert res.first_rain_day == "2026-12-03"  # first day with >= 2 mm, not the 1 mm day
    assert "Thu 03 Dec" in res.reason_en


def test_rain_after_day_three_does_not_trigger_wait():
    fc = make_forecast(rain=(0, 0, 0, 20.0, 0, 0, 0), et0=(5.0,) * 7)
    res = weather.water_and_spray(fc, "wheat", "heading", now=NOW)
    # crop use 1.15*35 = 40.25, net = 40.25 - 0.8*20 = 24.25 > 20
    assert res.decision == "water_within_2_days"
    assert res.net_mm == pytest.approx(24.2, abs=0.1)


def test_dry_hot_week_means_water():
    fc = make_forecast(et0=(6.0,) * 7)
    res = weather.water_and_spray(fc, "wheat", "heading", now=NOW)
    assert res.decision == "water_within_2_days"
    assert res.crop_use_7d_mm == pytest.approx(1.15 * 42, abs=0.1)


def test_cool_dry_week_means_no_water_needed():
    fc = make_forecast(et0=(2.0,) * 7)
    res = weather.water_and_spray(fc, "wheat", "tillering", now=NOW)
    assert res.decision == "no_water_needed"  # 0.75*14 = 10.5 mm <= 20


def test_net_exactly_at_threshold_is_no_water():
    fc = make_forecast(et0=(20 / 7 / 0.75,) * 7)  # crop use exactly 20 mm
    assert weather.water_and_spray(fc, "wheat", "tillering", now=NOW).decision == "no_water_needed"


def test_rice_and_wheat_use_different_kc():
    fc = make_forecast(et0=(3.0,) * 7)
    wheat = weather.water_and_spray(fc, "wheat", "tillering", now=NOW)
    rice = weather.water_and_spray(fc, "rice", "tillering", now=NOW)
    assert wheat.kc == 0.75 and rice.kc == 1.1
    assert wheat.crop_use_7d_mm == pytest.approx(15.8, abs=0.1)  # 0.75*21
    assert rice.crop_use_7d_mm == pytest.approx(23.1, abs=0.1)  # 1.1*21
    assert wheat.decision == "no_water_needed" and rice.decision == "water_within_2_days"
    assert "standing water" in rice.reason_en and "standing water" not in wheat.reason_en


def test_all_kc_values_from_spec():
    assert config.KC["wheat"] == {"sown": 0.4, "tillering": 0.75, "heading": 1.15, "ripening": 0.4}
    assert config.KC["rice"] == {"transplanted": 1.05, "tillering": 1.1, "flowering": 1.2, "ripening": 0.9}


def test_unknown_stage_falls_back_with_warning():
    res = weather.water_and_spray(make_forecast(), "wheat", "flowering", now=NOW)
    assert res.stage == "tillering" and res.kc == 0.75
    assert any("Unknown wheat stage" in w for w in res.warnings)


def test_unknown_crop_and_empty_forecast_do_not_crash():
    res = weather.water_and_spray(make_forecast(), "maize", "tillering", now=NOW)
    assert res.decision == "wait" and res.warnings and not res.spray_window.ok
    res = weather.water_and_spray(Forecast(), "wheat", "tillering", now=NOW)
    assert res.decision == "wait" and not res.spray_window.ok
    assert any("No forecast days" in w for w in res.warnings)


# ------------------------------------------------------------------ spray window


def test_calm_dry_day_gives_first_allowed_hour():
    res = weather.water_and_spray(make_forecast(), "wheat", "tillering", now=NOW)
    assert res.spray_window.ok and res.spray_window.start == "2026-12-01T06:00"


def test_window_never_starts_in_the_past():
    now = datetime(2026, 12, 1, 9, 30)
    w = weather.find_spray_window(make_forecast().hours, now)
    assert w.start == "2026-12-01T09:00"  # current hour is allowed, earlier hours are not


def test_after_17_moves_to_next_morning():
    w = weather.find_spray_window(make_forecast().hours, datetime(2026, 12, 1, 18, 10))
    assert w.start == "2026-12-02T06:00"


def test_windy_means_no_spray_window():
    res = weather.water_and_spray(make_forecast(wind=22.0), "wheat", "tillering", now=NOW)
    assert not res.spray_window.ok and res.spray_window.start is None
    assert "too windy" in res.spray_window.reason_en


def test_wind_exactly_15_is_not_allowed():
    assert not weather.find_spray_window(make_forecast(wind=15.0).hours, NOW).ok


def test_rain_probability_blocks_spraying():
    w = weather.find_spray_window(make_forecast(hour_prob=40.0).hours, NOW)
    assert not w.ok and "rain" in w.reason_en


def test_rain_within_next_6_hours_pushes_window_later():
    # rain only at 10:00 on day 1 -> starts 06:00..10:00 fail (10:00 is within their 6 h), 11:00 is first ok
    fc = make_forecast()
    for h in fc.hours:
        if h.time == "2026-12-01T10:00":
            h.rain_mm, h.rain_prob = 1.5, 80
    w = weather.find_spray_window(fc.hours, NOW)
    assert w.start == "2026-12-01T11:00"


def test_windy_mornings_only_then_calm_afternoon():
    # windy until 12:00 every day, calm after -> 12:00 start (12..18 calm)
    fc = make_forecast(hour_wind=lambda t: 20.0 if t.hour < 12 else 8.0)
    w = weather.find_spray_window(fc.hours, NOW)
    assert w.start == "2026-12-01T12:00"


def test_window_only_looks_72_hours_ahead():
    # calm only on day 5 -> outside 72 h
    fc = make_forecast(hour_wind=lambda t: 8.0 if t.day == 5 else 25.0)
    assert not weather.find_spray_window(fc.hours, NOW).ok


def test_missing_hourly_values_are_not_safe():
    fc = make_forecast()
    for h in fc.hours:
        h.wind_kmh = None
    w = weather.find_spray_window(fc.hours, NOW)
    assert not w.ok and "does not cover" in w.reason_en


# ------------------------------------------------------------------ normalise + fallback


def test_normalise_on_saved_sample():
    raw = json.loads(config.FORECAST_SAMPLE_PATH.read_text(encoding="utf-8"))
    fc = weather.normalise(raw)
    assert fc.source == "open-meteo-rest" and fc.timezone == "Asia/Karachi"
    assert len(fc.days) == 7 and len(fc.hours) == 168
    assert abs(fc.latitude - 31.72) < 0.1 and abs(fc.longitude - 72.98) < 0.1
    d = fc.days[0]
    assert all(v is not None for v in (d.rain_mm, d.rain_prob, d.et0_mm, d.wind_max_kmh, d.tmax_c))
    assert fc.hours[0].time.endswith("T00:00") and fc.hours[0].wind_kmh is not None
    assert not fc.warnings
    # the whole chain runs on the sample
    res = weather.water_and_spray(fc, "wheat", "tillering", now=datetime.strptime(fc.days[0].date, "%Y-%m-%d"))
    assert res.decision in ("wait", "water_within_2_days", "no_water_needed") and len(res.days) == 7


def test_normalise_accepts_mcp_style_text_content():
    raw = json.loads(config.FORECAST_SAMPLE_PATH.read_text(encoding="utf-8"))
    direct = weather.normalise(raw)
    mcp_like = {"content": [{"type": "text", "text": json.dumps(raw)}], "isError": False}
    via_mcp = weather.normalise(mcp_like, source="open-meteo-mcp")
    assert via_mcp.days == direct.days and via_mcp.hours == direct.hours
    assert via_mcp.source == "open-meteo-mcp"
    assert weather.normalise(json.dumps(raw)).days == direct.days  # plain JSON text


def test_normalise_bad_input_gives_warning_not_crash():
    fc = weather.normalise("not json at all")
    assert fc.days == [] and fc.warnings
    fc = weather.normalise({"daily": {"time": ["2026-12-01"], "precipitation_sum": [None]}})
    assert fc.days[0].rain_mm is None and any("hourly" in w for w in fc.warnings)


def test_network_failure_falls_back_to_flagged_sample(monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("offline")

    monkeypatch.setattr(weather, "fetch_forecast_json", boom)
    fc = weather.get_forecast_direct(31.42, 73.08)
    assert fc.source == "sample-offline" and len(fc.days) == 7
    assert any("offline" in w for w in fc.warnings) and any("SAVED SAMPLE" in w for w in fc.warnings)
    res = weather.water_and_spray(fc, "rice", "tillering")
    assert res.source == "sample-offline" and any("SAVED SAMPLE" in w for w in res.warnings)


def test_fetch_retries_once(monkeypatch):
    calls = []

    class Resp:
        def raise_for_status(self):
            pass

        def json(self):
            return {"daily": {}}

    def fake_get(*a, **k):
        calls.append(k["timeout"])
        if len(calls) == 1:
            raise TimeoutError("slow")
        return Resp()

    monkeypatch.setattr(weather.httpx, "get", fake_get)
    monkeypatch.setattr(weather.time, "sleep", lambda s: None)
    assert weather.fetch_forecast_json(1, 2) == {"daily": {}}
    assert calls == [20, 20]


# ------------------------------------------------------------------ days since last watering


def winter_week():
    """Punjab winter: dry, ET0 2 mm/day."""
    return make_forecast(et0=(2.0,) * 7)


def test_unknown_days_since_water_keeps_the_7_day_rule():
    a = weather.water_and_spray(winter_week(), "wheat", "tillering", now=NOW)
    b = weather.water_and_spray(winter_week(), "wheat", "tillering", now=NOW, days_since_water=None)
    assert a == b and a.decision == "no_water_needed" and a.soil_used_mm is None


def test_wheat_in_winter_first_watering_due():
    # 24 days after sowing-watering: 0.75*2*24 = 36 + next 2 days 3 = 39 mm > 35 -> water
    res = weather.water_and_spray(winter_week(), "wheat", "tillering", now=NOW, days_since_water=24)
    assert res.decision == "water_within_2_days"
    assert res.soil_used_mm == pytest.approx(39.0, abs=0.1)
    assert "24 days" in res.reason_en


def test_wheat_in_winter_recently_watered_needs_nothing():
    # 10 days: 15 + 3 = 18 mm <= 35
    res = weather.water_and_spray(winter_week(), "wheat", "tillering", now=NOW, days_since_water=10)
    assert res.decision == "no_water_needed" and res.soil_used_mm == pytest.approx(18.0, abs=0.1)


def test_just_watered_overrides_hot_week_rule():
    # hot week alone says water (1.15*42 = 48 mm), but watered yesterday: 1.15*6*1 + 13.8 = 20.7 <= 35
    res = weather.water_and_spray(make_forecast(et0=(6.0,) * 7), "wheat", "heading", now=NOW, days_since_water=1)
    assert res.decision == "no_water_needed"


def test_rain_still_wins_over_days_since_water():
    fc = make_forecast(rain=(0, 8.0, 0, 0, 0, 0, 0), et0=(2.0,) * 7)
    res = weather.water_and_spray(fc, "wheat", "tillering", now=NOW, days_since_water=40)
    assert res.decision == "wait"


def test_rain_in_next_2_days_counts_against_soil_use():
    # 3 mm rain on day 2 (rain_3d < 5, no wait): 36 + 3 - 2.4 = 36.6 > 35 still water; at 23 days 34.5+3-2.4 = 35.1
    fc = make_forecast(rain=(0, 3.0, 0, 0, 0, 0, 0), et0=(2.0,) * 7)
    res = weather.water_and_spray(fc, "wheat", "tillering", now=NOW, days_since_water=22)
    assert res.soil_used_mm == pytest.approx(0.75 * 2 * 22 + 3 - 2.4, abs=0.1)
    assert res.decision == "no_water_needed"  # 33.6 <= 35


def test_rice_uses_its_own_soil_limit():
    res = weather.water_and_spray(make_forecast(et0=(5.0,) * 7), "rice", "tillering", now=NOW, days_since_water=5)
    assert res.decision == "water_within_2_days"  # 1.1*5*5 + 11 = 38.5 > 30
    assert "standing water" in res.reason_en


def test_bad_days_since_water_is_ignored_with_warning():
    res = weather.water_and_spray(winter_week(), "wheat", "tillering", now=NOW, days_since_water=-3)
    assert res.days_since_water is None and res.decision == "no_water_needed"
    assert any("Ignored days since last watering" in w for w in res.warnings)
