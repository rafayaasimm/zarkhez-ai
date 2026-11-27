"""Weather and water: Open-Meteo forecast + the water and spray-window rules.

Golden rule: plain code decides. Nothing here calls Gemini.

- fetch_forecast_json(lat, lon): raw Open-Meteo REST response (the direct backup
  for when the Open-Meteo MCP server fails; Phase 7 adds the MCP path).
- normalise(forecast_json): any Open-Meteo response (REST dict, MCP tool result,
  JSON text) -> one internal Forecast shape.
- get_forecast_direct(lat, lon): fetch + normalise, falling back to the saved
  Chiniot sample (flagged in warnings) when the network call fails.
- water_and_spray(forecast, crop, stage): CLAUDE.md section 6 water rule and
  spray window -> WaterResult.
"""

from __future__ import annotations

import json
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

import httpx

from backend import config
from backend.schemas import DayWater, DayWeather, Forecast, HourWeather, SprayWindow, WaterResult

DAILY_VARS = [
    "precipitation_sum",
    "precipitation_probability_max",
    "et0_fao_evapotranspiration",
    "wind_speed_10m_max",
    "temperature_2m_max",
]
HOURLY_VARS = ["precipitation", "precipitation_probability", "wind_speed_10m"]

# Pakistan has no daylight saving time: Asia/Karachi is always UTC+5.
PKT = timezone(timedelta(hours=5), "PKT")


# ------------------------------------------------------------------ fetching


def forecast_params(lat: float, lon: float) -> dict[str, Any]:
    """Query parameters for the Open-Meteo forecast (also usable for the MCP tool)."""
    return {
        "latitude": lat,
        "longitude": lon,
        "daily": ",".join(DAILY_VARS),
        "hourly": ",".join(HOURLY_VARS),
        "timezone": config.WEATHER_TIMEZONE,
        "forecast_days": 7,
        "wind_speed_unit": "kmh",
        "precipitation_unit": "mm",
    }


def fetch_forecast_json(lat: float, lon: float) -> dict:
    """Call the Open-Meteo REST API: 20 s timeout, one retry. Raises on failure."""
    last: Exception | None = None
    for attempt in (1, 2):
        try:
            r = httpx.get(config.OPEN_METEO_URL, params=forecast_params(lat, lon), timeout=config.WEATHER_TIMEOUT_S)
            r.raise_for_status()
            return r.json()
        except Exception as exc:  # noqa: BLE001 - any failure -> retry once, then raise
            last = exc
            if attempt == 1:
                time.sleep(1)
    raise RuntimeError(f"Open-Meteo failed twice: {type(last).__name__}: {last}")


def save_sample(raw: dict, path: Path = config.FORECAST_SAMPLE_PATH) -> Path:
    """Save a raw Open-Meteo response for the offline fallback."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(raw, indent=1), encoding="utf-8")
    return path


def load_sample(path: Path = config.FORECAST_SAMPLE_PATH) -> Forecast:
    """The saved Chiniot forecast, clearly flagged as old sample data."""
    if not path.exists():
        return Forecast(source="none", warnings=[f"No live forecast and no saved sample at {path.name}."])
    fc = normalise(json.loads(path.read_text(encoding="utf-8")), source="sample-offline")
    first = fc.days[0].date if fc.days else "?"
    fc.warnings.append(
        f"Live forecast unavailable: using the SAVED SAMPLE forecast for Chiniot starting {first}, not today's weather."
    )
    return fc


def get_forecast_direct(lat: float, lon: float) -> Forecast:
    """Live forecast from Open-Meteo REST, or the flagged offline sample if that fails."""
    try:
        return normalise(fetch_forecast_json(lat, lon), source="open-meteo-rest")
    except Exception as exc:  # noqa: BLE001
        fc = load_sample()
        fc.warnings.insert(0, f"Open-Meteo REST failed ({exc}).")
        return fc


# ------------------------------------------------------------------ normalising


def _unwrap(forecast_json: Any) -> dict:
    """Turn REST dicts, MCP CallToolResult-like objects or JSON text into the Open-Meteo dict."""
    obj = forecast_json
    if hasattr(obj, "content") and not isinstance(obj, dict):  # mcp CallToolResult object
        obj = {"content": [c.model_dump() if hasattr(c, "model_dump") else c for c in obj.content]}
    if isinstance(obj, (bytes, str)):
        obj = json.loads(obj)
    if isinstance(obj, list):  # a bare MCP content list
        obj = {"content": obj}
    if isinstance(obj, dict) and "daily" not in obj and "hourly" not in obj:
        if isinstance(obj.get("structuredContent"), dict):
            return _unwrap(obj["structuredContent"])
        for part in obj.get("content") or []:
            text = part.get("text") if isinstance(part, dict) else getattr(part, "text", None)
            if text:
                try:
                    inner = json.loads(text)
                except ValueError:
                    continue
                if isinstance(inner, dict) and ("daily" in inner or "hourly" in inner):
                    return inner
    if not isinstance(obj, dict):
        raise ValueError("forecast is not a JSON object")
    return obj


def _num(values: Any, i: int) -> Optional[float]:
    """values[i] as float, or None if missing."""
    try:
        v = values[i]
    except (IndexError, KeyError, TypeError):
        return None
    return None if v is None else float(v)


def normalise(forecast_json: Any, source: str = "open-meteo-rest") -> Forecast:
    """Any Open-Meteo forecast response -> Forecast. Never raises; problems go to warnings."""
    try:
        raw = _unwrap(forecast_json)
    except Exception as exc:  # noqa: BLE001
        return Forecast(source="none", warnings=[f"Could not read the forecast: {exc}"])

    daily, hourly = raw.get("daily") or {}, raw.get("hourly") or {}
    days = [
        DayWeather(
            date=str(d)[:10],
            rain_mm=_num(daily.get("precipitation_sum"), i),
            rain_prob=_num(daily.get("precipitation_probability_max"), i),
            et0_mm=_num(daily.get("et0_fao_evapotranspiration"), i),
            wind_max_kmh=_num(daily.get("wind_speed_10m_max"), i),
            tmax_c=_num(daily.get("temperature_2m_max"), i),
        )
        for i, d in enumerate(daily.get("time") or [])
    ]
    hours = [
        HourWeather(
            time=str(t)[:16],
            rain_mm=_num(hourly.get("precipitation"), i),
            rain_prob=_num(hourly.get("precipitation_probability"), i),
            wind_kmh=_num(hourly.get("wind_speed_10m"), i),
        )
        for i, t in enumerate(hourly.get("time") or [])
    ]
    warnings = []
    if not days:
        warnings.append("Forecast has no daily data.")
    if not hours:
        warnings.append("Forecast has no hourly data.")
    wind_unit = (raw.get("hourly_units") or {}).get("wind_speed_10m")
    if wind_unit and wind_unit != "km/h":
        warnings.append(f"Hourly wind unit is {wind_unit}, expected km/h.")
    return Forecast(
        latitude=raw.get("latitude"),
        longitude=raw.get("longitude"),
        timezone=raw.get("timezone") or config.WEATHER_TIMEZONE,
        source=source,
        days=days,
        hours=hours,
        warnings=warnings,
    )


# ------------------------------------------------------------------ decisions


def _fmt_day(date: str) -> str:
    """'2026-11-28' -> 'Sat 28 Nov'."""
    try:
        return datetime.strptime(date, "%Y-%m-%d").strftime("%a %d %b")
    except ValueError:
        return date


def find_spray_window(hours: list[HourWeather], now: datetime) -> SprayWindow:
    """First start hour 06:00-17:00 in the next 72 h where that hour and the next 6
    hours all have wind < 15 km/h, rain < 0.2 mm and rain probability < 30 %.

    Missing values count as NOT safe. now is naive local time (Asia/Karachi).
    """
    parsed = []
    for h in hours:
        try:
            parsed.append((datetime.strptime(h.time, "%Y-%m-%dT%H:%M"), h))
        except ValueError:
            continue
    if not parsed:
        return SprayWindow(ok=False, reason_en="No hourly forecast, so no safe spray time can be given.")

    start_from = now.replace(minute=0, second=0, microsecond=0)
    end = now + timedelta(hours=config.SPRAY_LOOKAHEAD_H)
    by_time = {t: h for t, h in parsed}
    need = config.SPRAY_DRY_HOURS_AFTER + 1
    blockers = {"wind": 0, "rain": 0, "missing": 0}
    for t, _ in parsed:
        if t < start_from or t > end or not (config.SPRAY_START_HOUR <= t.hour <= config.SPRAY_END_HOUR):
            continue
        ok = True
        for k in range(need):
            h = by_time.get(t + timedelta(hours=k))
            if h is None or h.wind_kmh is None or h.rain_mm is None or h.rain_prob is None:
                blockers["missing"] += 1
                ok = False
                break
            if h.wind_kmh >= config.SPRAY_MAX_WIND_KMH:
                blockers["wind"] += 1
                ok = False
                break
            if h.rain_mm >= config.SPRAY_MAX_RAIN_MM or h.rain_prob >= config.SPRAY_MAX_RAIN_PROB:
                blockers["rain"] += 1
                ok = False
                break
        if ok:
            return SprayWindow(
                start=t.strftime("%Y-%m-%dT%H:%M"),
                ok=True,
                reason_en=(
                    f"{t.strftime('%a %d %b %H:%M')} is the first calm, dry start: wind under "
                    f"{config.SPRAY_MAX_WIND_KMH:g} km/h and no rain for {need} hours."
                ),
            )
    main = max(blockers, key=blockers.get)
    why = {
        "wind": "too windy",
        "rain": "rain is likely within 6 hours",
        "missing": "the forecast does not cover it",
    }[main] if any(blockers.values()) else "no daytime hours in the forecast"
    return SprayWindow(ok=False, reason_en=f"No safe spray time in the next 72 hours ({why}). Do not spray yet.")


def _fallback(crop: str, stage: str, reason: str, source: str, warnings: list[str]) -> WaterResult:
    """Safe result when there is no usable forecast: wait and check again."""
    return WaterResult(
        decision="wait",
        reason_en=reason,
        crop=crop,
        stage=stage,
        spray_window=SprayWindow(ok=False, reason_en="No forecast, so no safe spray time can be given."),
        source=source,
        warnings=warnings,
    )


def water_and_spray(
    forecast: Forecast,
    crop: str,
    stage: str,
    now: Optional[datetime] = None,
    days_since_water: Optional[int] = None,
) -> WaterResult:
    """CLAUDE.md section 6 water rule + spray window. Never raises.

    now: naive local time for the spray window (default: current time in Pakistan).
    days_since_water: optional, from the farmer. None (unknown) -> the plain 7-day rule.
      Known -> after the rain check, the soil-water estimate replaces the 7-day rule
      (see SOIL_READY_WATER_MM in config.py).
    """
    warnings = list(forecast.warnings)
    if days_since_water is not None:
        try:
            days_since_water = int(days_since_water)
            if days_since_water < 0:
                raise ValueError
        except (TypeError, ValueError):
            warnings.append(f"Ignored days since last watering '{days_since_water}' (not a whole number >= 0).")
            days_since_water = None
    crop = (crop or "").strip().lower()
    stage = (stage or "").strip().lower()
    if crop not in config.KC:
        warnings.append(f"Unknown crop '{crop}'; water advice skipped.")
        return _fallback(crop, stage, "Crop not known, so no water advice. Choose wheat or rice.", forecast.source, warnings)
    if stage not in config.KC[crop]:
        default = config.DEFAULT_STAGE[crop]
        warnings.append(f"Unknown {crop} stage '{stage}'; used '{default}'.")
        stage = default
    kc = config.KC[crop][stage]

    days = forecast.days[:7]
    if not days:
        warnings.append("No forecast days; water decision defaulted to wait.")
        return _fallback(crop, stage, "No weather forecast right now. Check again later before watering.", forecast.source, warnings)
    if len(days) < 7:
        warnings.append(f"Forecast has only {len(days)} days instead of 7.")
    if any(d.et0_mm is None for d in days) or any(d.rain_mm is None for d in days):
        warnings.append("Some forecast days are missing rain or ET0; counted as 0.")

    rows = [
        DayWater(
            date=d.date,
            rain_mm=round(d.rain_mm or 0.0, 1),
            rain_prob=d.rain_prob,
            et0_mm=round(d.et0_mm or 0.0, 2),
            kc=kc,
            crop_use_mm=round(kc * (d.et0_mm or 0.0), 2),
            wind_max_kmh=d.wind_max_kmh,
            tmax_c=d.tmax_c,
        )
        for d in days
    ]
    crop_use = sum(kc * (d.et0_mm or 0.0) for d in days)
    rain_3d = sum(d.rain_mm or 0.0 for d in days[:3])
    rain_7d = sum(d.rain_mm or 0.0 for d in days)
    net = crop_use - config.EFFECTIVE_RAIN_FACTOR * rain_7d
    first_rain = next((d.date for d in days if (d.rain_mm or 0.0) >= config.RAIN_DAY_MM), None)

    soil_used = None
    if days_since_water is not None:
        ahead = days[: config.WATER_LOOKAHEAD_DAYS]
        mean_et0 = sum(d.et0_mm or 0.0 for d in days) / len(days)
        soil_used = (
            kc * mean_et0 * days_since_water
            + sum(kc * (d.et0_mm or 0.0) for d in ahead)
            - config.EFFECTIVE_RAIN_FACTOR * sum(d.rain_mm or 0.0 for d in ahead)
        )
    ready = config.SOIL_READY_WATER_MM[crop]

    if rain_3d >= config.RAIN_WAIT_3D_MM:
        decision = "wait"
        when = f", starting {_fmt_day(first_rain)}" if first_rain else ""
        reason = f"About {rain_3d:.0f} mm of rain is expected in the next 3 days{when}. Wait for the rain instead of watering."
    elif soil_used is not None:
        if soil_used > ready:
            decision = "water_within_2_days"
            reason = (
                f"It is {days_since_water} days since the last watering; the crop has used about {soil_used:.0f} mm "
                f"from the soil by 2 days from now, more than the soil can easily give. Water within 2 days."
            )
        else:
            decision = "no_water_needed"
            reason = (
                f"It is {days_since_water} days since the last watering; the crop will have used about "
                f"{soil_used:.0f} mm by 2 days from now, so the soil still holds enough water."
            )
    elif net > config.WATER_NET_MM:
        decision = "water_within_2_days"
        reason = (
            f"The crop will use about {crop_use:.0f} mm of water this week and only {rain_7d:.0f} mm of rain is "
            f"expected. Water within 2 days."
        )
    else:
        decision = "no_water_needed"
        reason = (
            f"The crop will use about {crop_use:.0f} mm this week and {rain_7d:.0f} mm of rain is expected, "
            f"so no extra water is needed now."
        )
    if crop == "rice":
        reason += " For a field with standing water, judge the water level yourself; this is rain advice only."

    if now is None:
        now = datetime.now(PKT).replace(tzinfo=None)
    window = find_spray_window(forecast.hours, now)

    return WaterResult(
        decision=decision,
        reason_en=reason,
        crop=crop,
        stage=stage,
        kc=kc,
        crop_use_7d_mm=round(crop_use, 1),
        rain_3d_mm=round(rain_3d, 1),
        rain_7d_mm=round(rain_7d, 1),
        net_mm=round(net, 1),
        first_rain_day=first_rain,
        days_since_water=days_since_water,
        soil_used_mm=None if soil_used is None else round(soil_used, 1),
        days=rows,
        spray_window=window,
        source=forecast.source,
        warnings=warnings,
    )
