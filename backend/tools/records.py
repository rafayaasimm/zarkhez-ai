"""Farm log line and evidence report text (plain Python, no Gemini).

The boss agent writes these through the file-system MCP server:
- log_line(): one line appended to farm_records/log.md after every run.
- report_text(): a short Markdown report for the agriculture officer, written
  only when the farmer said yes (report_approved, or POST /api/report/{run_id}).

Both hold: date, location (lat/lon and the place name if known), crop, stage,
lesion %, leaf verdict, bottle (product name / type), water advice, spray
window, and the officer line.

Safety (CLAUDE.md section 6): no dose or quantity of any chemical is ever
written here. Free text that could carry one (what the farmer said, the bottle
name, the reply) goes through strip_doses(), which uses the same dose finder as
the reply safety check (tools/reply.find_doses).
"""

from __future__ import annotations

import math
from typing import Any, Optional

from backend import config
from backend.tools.reply import find_doses

OFFICER_LINE = "Please confirm with your agriculture officer."
NO_DOSE_LINE = ("No dose or quantity of any chemical is given in this record. Follow the product label and "
                "confirm with your agriculture officer before any spray.")
PLACE_MATCH_KM = 15.0  # lat/lon within this distance of a known town -> use its name


def _get(obj: Any, name: str, default: Any = None) -> Any:
    """Field from a Pydantic model or dict (None-safe)."""
    if obj is None:
        return default
    if isinstance(obj, dict):
        return obj.get(name, default)
    return getattr(obj, name, default)


def _clean(text: Optional[str]) -> str:
    """One line: no newlines or '|' (the log uses '|' between fields)."""
    return " ".join(str(text or "").replace("|", "/").split())


def strip_doses(text: Optional[str]) -> str:
    """Remove anything that looks like a chemical amount ('50 ml', '2 گرام', ...)."""
    out = str(text or "")
    for hit in sorted(set(find_doses(out)), key=len, reverse=True):
        out = out.replace(hit, "[amount removed]")
    return out


def _km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in km (haversine)."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371.0 * 2 * math.asin(math.sqrt(a))


def place_name(lat: Optional[float], lon: Optional[float], place: str = "") -> str:
    """The place the farmer gave, else the nearest known town (config.LOCATIONS) within 15 km, else ''."""
    if _clean(place):
        return _clean(place)
    if lat is None or lon is None:
        return ""
    best = min(config.LOCATIONS.items(), key=lambda kv: _km(lat, lon, *kv[1]))
    return best[0].title() if _km(lat, lon, *best[1]) <= PLACE_MATCH_KM else ""


def location_text(lat: Optional[float], lon: Optional[float], place: str = "") -> str:
    """'Chiniot (31.7200, 72.9800)', or just the coordinates / name."""
    name = place_name(lat, lon, place)
    coords = f"{lat:.4f}, {lon:.4f}" if lat is not None and lon is not None else ""
    if name and coords:
        return f"{name} ({coords})"
    return name or coords or "not given"


def _window(water: Any) -> str:
    sw = _get(water, "spray_window")
    if water is None:
        return "not checked"
    return str(_get(sw, "start")) if _get(sw, "ok") else "none in the next 72 h"


def _lesion(leaf: Any) -> str:
    pct = _get(leaf, "lesion_pct")
    return f"{pct} %" if pct is not None else "not measured"


def _bottle(bottle: Any) -> str:
    name = _clean(strip_doses(_get(bottle, "product_name"))) or "name not read"
    return f"{name}, type {_get(bottle, 'product_type', 'unknown')}"


def log_line(run_id: str, when: str, place: str, crop: str, stage: str,
             request: Any = None, water: Any = None, leaf: Any = None,
             bottle: Any = None, spray: Any = None, reply: Any = None,
             lat: Optional[float] = None, lon: Optional[float] = None) -> str:
    """One Markdown list line for log.md, e.g.
    '- 2026-11-27 18:00 PKT | run r1 | Chiniot (31.7200, 72.9800) | wheat tillering | asked: leaf+spray |
       water: no_water_needed (rain 7d 0.0 mm) | spray window: 2026-11-28T07:00 |
       leaf: confident Wheat___Yellow_Rust, damage 12.3 % | bottle: X, type insecticide | spray: wrong_type |
       Please confirm with your agriculture officer.'
    """
    parts = [f"- {when} PKT", f"run {run_id}", location_text(lat, lon, place), f"{crop} {stage}".strip()]
    asked = [w for w, flag in (("water", _get(request, "wants_water")), ("leaf", _get(request, "wants_leaf")),
                               ("spray", _get(request, "wants_spray"))) if flag]
    if asked:
        parts.append("asked: " + "+".join(asked))
    if water is not None:
        parts.append(f"water: {_get(water, 'decision')} (rain 7d {_get(water, 'rain_7d_mm')} mm)")
        parts.append(f"spray window: {_window(water)}")
    if leaf is not None:
        parts.append(f"leaf: {_get(leaf, 'verdict')} {_get(leaf, 'label')}, damage {_lesion(leaf)}")
    if bottle is not None:
        parts.append(f"bottle: {_bottle(bottle)}")
    if spray is not None:
        parts.append(f"spray: {_get(spray, 'verdict')}")
    if reply is not None:
        parts.append(f"reply: {_clean(strip_doses(_get(reply, 'english')))}")
    parts.append(OFFICER_LINE)
    return " | ".join(_clean(p) if i else p for i, p in enumerate(parts))


def report_name(run_id: str) -> str:
    """File name of the evidence report inside farm_records."""
    return f"report_{run_id}.md"


def report_text(run_id: str, when: str, place: str, crop: str, stage: str,
                request: Any = None, water: Any = None, leaf: Any = None,
                bottle: Any = None, spray: Any = None, reply: Any = None,
                lat: Optional[float] = None, lon: Optional[float] = None) -> str:
    """Short Markdown evidence report for the agriculture officer."""
    lines = [
        f"# Zarkhez AI field report ({run_id})",
        "",
        f"- Date: {when} PKT",
        f"- Location: {location_text(lat, lon, place)}",
        f"- Crop: {crop}",
        f"- Stage: {stage or 'not given'}",
    ]
    if request is not None and _get(request, "transcript"):
        lines.append(f"- Farmer said: {_clean(strip_doses(_get(request, 'transcript')))}")

    lines += ["", "## Leaf"]
    if leaf is not None:
        lines += [f"- Verdict: {_get(leaf, 'verdict')}", f"- Label: {_get(leaf, 'label')}",
                  f"- Model score: {_get(leaf, 'model_score')}", f"- Damaged area (lesion): {_lesion(leaf)}",
                  f"- Reason: {_clean(_get(leaf, 'reason_en'))}"]
        if _get(leaf, "verdict") == "not_sure":
            lines.append("- The app was NOT sure about this leaf; the label is only a guess.")
    else:
        lines.append("- No leaf photo was checked.")

    lines += ["", "## Bottle and spray"]
    if bottle is not None:
        lines.append(f"- Bottle: {_bottle(bottle)}")
        if _get(bottle, "active_ingredient"):
            lines.append(f"- Active ingredient (name only): {_clean(strip_doses(_get(bottle, 'active_ingredient')))}")
    else:
        lines.append("- No bottle photo was checked.")
    if spray is not None:
        lines.append(f"- Check: {_get(spray, 'verdict')}: {_clean(_get(spray, 'reason_en'))}")

    lines += ["", "## Water and weather"]
    if water is not None:
        lines += [f"- Water advice: {_get(water, 'decision')}: {_clean(_get(water, 'reason_en'))}",
                  f"- Crop water use next 7 days: {_get(water, 'crop_use_7d_mm')} mm; "
                  f"rain forecast 7 days: {_get(water, 'rain_7d_mm')} mm",
                  f"- Spray window: {_window(water)}",
                  f"- Forecast source: {_get(water, 'source')}"]
    else:
        lines.append("- Weather was not checked for this request.")

    if reply is not None:
        lines += ["", "## Advice given to the farmer",
                  f"- Urdu: {_clean(strip_doses(_get(reply, 'urdu')))}",
                  f"- English: {_clean(strip_doses(_get(reply, 'english')))}"]
    lines += ["", f"**{OFFICER_LINE}**", "", NO_DOSE_LINE]
    return "\n".join(lines) + "\n"
