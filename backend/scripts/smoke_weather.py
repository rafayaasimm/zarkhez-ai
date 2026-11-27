"""Smoke test: live Open-Meteo forecast -> water and spray decisions (no Gemini).

    python -m backend.scripts.smoke_weather [--save-sample]

Runs Chiniot and Faisalabad for wheat tillering and rice tillering.
--save-sample writes the raw Chiniot response to data/samples/forecast_chiniot.json.
"""

from __future__ import annotations

import sys
import time

from backend import config
from backend.tools import weather


def show(city: str, fc, crop: str, stage: str) -> None:
    res = weather.water_and_spray(fc, crop, stage)
    print(f"\n--- {city} | {crop} {stage} (Kc {res.kc}) | source={res.source}")
    print(f"decision : {res.decision}")
    print(f"reason   : {res.reason_en}")
    print(f"numbers  : crop use 7d {res.crop_use_7d_mm} mm, rain 3d {res.rain_3d_mm} mm, "
          f"rain 7d {res.rain_7d_mm} mm, net {res.net_mm} mm, first rain day {res.first_rain_day}")
    sw = res.spray_window
    print(f"spray    : ok={sw.ok} start={sw.start} | {sw.reason_en}")
    if res.warnings:
        print(f"warnings : {res.warnings}")


def main() -> int:
    save = "--save-sample" in sys.argv
    for city, (lat, lon) in config.LOCATIONS.items():
        t = time.time()
        try:
            raw = weather.fetch_forecast_json(lat, lon)
            fc = weather.normalise(raw, source="open-meteo-rest")
            if save and city == "chiniot":
                print(f"saved sample -> {weather.save_sample(raw)}")
        except Exception as exc:  # noqa: BLE001
            print(f"{city}: live fetch failed ({exc}); using fallback")
            fc = weather.get_forecast_direct(lat, lon)
        print(f"\n===== {city.title()} ({lat}, {lon}), fetched in {time.time() - t:.1f} s")
        print("date        rain mm  prob %  ET0 mm  wind max  tmax")
        for d in fc.days:
            print(f"{d.date}  {d.rain_mm:7}  {d.rain_prob!s:>6}  {d.et0_mm:6}  {d.wind_max_kmh:8}  {d.tmax_c}")
        for crop in ("wheat", "rice"):
            show(city.title(), fc, crop, "tillering")
    return 0


if __name__ == "__main__":
    sys.exit(main())
