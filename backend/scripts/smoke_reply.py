"""Smoke test for Phase 6: Urdu reply (real Gemini) + Urdu voice (real edge-tts).

4 scenarios. The inputs are SAMPLE data made up for the test (synthetic forecasts,
model scores and Gemini leaf answers), but they go through the real plain-code
modules (weather.water_and_spray, leaf.decide_leaf, spray.check_spray) before the
reply is written:
  1. wrong_spray_rain : wheat yellow rust, insecticide bottle, rain tomorrow
  2. healthy_dry      : healthy wheat leaf, dry hot week
  3. not_sure         : rice leaf, model and Gemini disagree
  4. retake           : the photo is not a leaf

Run:  python -m backend.scripts.smoke_reply [scenario_name ...]
Writes files/smoke_reply_<n>/reply.mp3 and prints Urdu + English for each.
"""

from __future__ import annotations

import sys
from datetime import datetime, timedelta

from backend.schemas import DayWeather, DiseasePrediction, Forecast, HourWeather, LeafCheck
from backend.tools import leaf, reply, spray, voice, weather

NOW = datetime(2026, 11, 27, 18, 0)  # Friday evening, Pakistan time
TODAY = NOW.date()


def forecast(rain_by_day: list[float], et0: float, wind: float) -> Forecast:
    """SAMPLE 7-day forecast; hourly rain spread over 10:00-15:00 on rainy days."""
    days, hours = [], []
    for i, rain in enumerate(rain_by_day):
        d = TODAY + timedelta(days=i)
        days.append(DayWeather(date=d.isoformat(), rain_mm=rain, rain_prob=80 if rain else 5, et0_mm=et0,
                               wind_max_kmh=wind, tmax_c=24))
        for h in range(24):
            wet = rain > 0 and 10 <= h <= 15
            hours.append(HourWeather(time=f"{d.isoformat()}T{h:02d}:00", rain_mm=rain / 6 if wet else 0.0,
                                     rain_prob=80 if wet else 5, wind_kmh=wind))
    return Forecast(latitude=31.72, longitude=72.98, source="sample-offline", days=days, hours=hours,
                    warnings=["SAMPLE forecast made up for the smoke test."])


def pred(crop: str, label: str, score: float, top: str | None = None) -> DiseasePrediction:
    top = top or label
    cat = "healthy" if "Healthy" in label else ("not_a_leaf" if label == "Invalid" else "fungal_disease")
    return DiseasePrediction(top_label=top, top_score=score, crop_of_top=top.split("___")[0].lower(),
                             category=cat, in_crop_label=label, in_crop_score=score)


def scenarios():
    rainy = forecast([0, 8, 4, 0, 0, 0, 0], et0=2.0, wind=8)
    dry = forecast([0] * 7, et0=4.5, wind=8)

    # 1. wrong spray + rain
    l1 = leaf.decide_leaf(pred("wheat", "Wheat___Yellow_Rust", 0.91),
                          LeafCheck(is_leaf=True, photo_ok=True, crop_seen="wheat", looks_sick=True,
                                    chosen_label="Wheat___Yellow_Rust", confidence=0.85), "wheat", lesion_pct=18.0)
    w1 = weather.water_and_spray(rainy, "wheat", "tillering", now=NOW)
    yield "wrong_spray_rain", {"crop": "wheat", "today": TODAY, "water": w1, "leaf": l1,
                               "spray": spray.check_spray(l1.category, "insecticide")}

    # 2. healthy + dry
    l2 = leaf.decide_leaf(pred("wheat", "Wheat___Healthy", 0.88),
                          LeafCheck(is_leaf=True, photo_ok=True, crop_seen="wheat", looks_sick=False,
                                    chosen_label="Wheat___Healthy", confidence=0.8), "wheat", lesion_pct=1.0)
    w2 = weather.water_and_spray(dry, "wheat", "heading", now=NOW)
    yield "healthy_dry", {"crop": "wheat", "today": TODAY, "water": w2, "leaf": l2,
                          "spray": spray.check_spray(l2.category, None)}

    # 3. not_sure leaf (model says brown spot, Gemini says leaf blast)
    l3 = leaf.decide_leaf(pred("rice", "Rice___Brown_Spot", 0.62),
                          LeafCheck(is_leaf=True, photo_ok=True, crop_seen="rice", looks_sick=True,
                                    chosen_label="Rice___Leaf_Blast", confidence=0.6), "rice", lesion_pct=9.0)
    yield "not_sure", {"crop": "rice", "today": TODAY, "leaf": l3, "spray": spray.check_spray(l3.category, None)}

    # 4. retake (not a leaf)
    l4 = leaf.decide_leaf(pred("wheat", "Invalid", 0.7),
                          LeafCheck(is_leaf=False, photo_ok=False, retake_hint_en="Photo shows soil, not a leaf."),
                          "wheat")
    yield "retake", {"crop": "wheat", "today": TODAY, "leaf": l4, "spray": spray.check_spray(l4.category, None)}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    only = set(sys.argv[1:])  # optional: scenario names to run
    for n, (name, facts) in enumerate(scenarios(), start=1):
        if only and name not in only:
            continue
        prepared = reply.prepare_facts(facts)
        r = reply.write_reply(prepared)
        v = voice.speak_detail(r.urdu, f"smoke_reply_{n}")
        print(f"=== {n}. {name}")
        print(f"   leaf={prepared['leaf_verdict']} spray={prepared['spray_verdict']} "
              f"water={prepared['water_decision']} officer_line={prepared['spray_involved']}")
        print(f"   template ur: {reply.template_reply(prepared)[0]}")
        print(f"   source: {r.source}")
        print(f"   URDU:    {r.urdu}")
        print(f"   ENGLISH: {r.english}")
        print(f"   safety check now: {reply.check_reply(r.urdu, r.english, prepared) or 'OK'}")
        if r.problems:
            print(f"   problems seen: {r.problems}")
        if r.warnings or r.error:
            print(f"   warnings: {r.warnings} error: {r.error}")
        print(f"   mp3: {v.path} voice={v.voice} {v.warnings or ''} {v.error or ''}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
