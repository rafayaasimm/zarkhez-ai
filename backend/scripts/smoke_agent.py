"""Smoke test, Phase 8: the boss agent end to end on 4 scenarios (real Gemini, MCP, model, edge-tts).

    python -m backend.scripts.smoke_agent [--pause 60] [1 2 3 4]

  1. wheat_wrong_spray : yellow-rust wheat leaf + insecticide bottle, typed Roman Urdu asking about the spray
  2. rice_healthy_dry  : healthy rice leaf, typed Urdu asking whether to water (real Faisalabad forecast)
  3. water_voice       : voice note 01 (wheat, "water or wait?"), no photos
  4. blurry_photo      : SYNTHETIC blurred wheat leaf, typed "what happened to the leaf?"

Photos are public dataset samples (see data/samples/manifest.csv); the text messages are
written for the test. Prints every step, the tools the agent chose, the reply and the
number of Gemini calls, then a table comparing the tools across scenarios.
"""

from __future__ import annotations

import asyncio
import sys
import time

from backend import config
from backend.agent import runner
from backend.schemas import RunInputs
from backend.tools import disease

S = "data/samples/"
SCENARIOS = {
    "1": ("wheat_wrong_spray", RunInputs(
        crop="wheat", stage="tillering", lat=config.LOCATIONS["chiniot"][0], lon=config.LOCATIONS["chiniot"][1],
        place="Chiniot", text="Meri gandum ke patton par peeli dhariyan hain. Ye spray theek hai? Spray kab karoon?",
        leaf_photo=S + "demo/wheat_yellow_rust/jic_YellowRust2606.png",
        bottle_photo=S + "bottles/bottle_insecticide_02.jpg")),
    "2": ("rice_healthy_dry", RunInputs(
        crop="rice", stage="tillering", lat=config.LOCATIONS["faisalabad"][0], lon=config.LOCATIONS["faisalabad"][1],
        place="Faisalabad", text="میرے دھان کا پتا دیکھیں، اور بتائیں پانی لگاؤں یا نہیں؟",
        leaf_photo=S + "demo/rice_healthy/rl06h_healthy_246.jpg")),
    "3": ("water_voice", RunInputs(
        crop="wheat", stage="tillering", lat=config.LOCATIONS["chiniot"][0], lon=config.LOCATIONS["chiniot"][1],
        place="Chiniot", audio_path=S + "voice/voice_01_water_wheat.m4a")),
    "4": ("blurry_photo", RunInputs(
        crop="wheat", stage="tillering", lat=config.LOCATIONS["chiniot"][0], lon=config.LOCATIONS["chiniot"][1],
        place="Chiniot", text="Patte ko kya hua hai?", leaf_photo=S + "blurry/wheat_blurry_SYNTHETIC_01.jpg")),
}


async def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    pause = 0
    if "--pause" in args:  # seconds between scenarios (free-tier Gemini has a per-minute limit)
        i = args.index("--pause")
        pause = int(args[i + 1])
        del args[i:i + 2]
    pick = args or list(SCENARIOS)
    print(f"model {config.GEMINI_MODEL}; loading the disease model first (not timed)...")
    disease.load_model()
    chosen: dict[str, list[str]] = {}
    total_calls = 0
    for n, key in enumerate(pick):
        if n and pause:
            await asyncio.sleep(pause)
        name, inputs = SCENARIOS[key]
        t0 = time.perf_counter()
        res = await runner.analyze(inputs, run_id=f"smoke_agent_{key}")
        secs = time.perf_counter() - t0
        total_calls += res.gemini_calls
        print("\n" + "=" * 100)
        print(f"{key}. {name} | mode={res.mode} | {secs:.1f} s | Gemini calls {res.gemini_calls}")
        print("=" * 100)
        for i, s in enumerate(res.steps, 1):
            print(f"{i:2d}. [{s.by:8s}] {s.agent:8s} {s.tool:22s} via={s.via:6s} {s.status:8s} {s.ms:6d} ms | {s.detail_en}")
        tools = [s.tool for s in res.steps if s.by == "adk" and s.tool not in ("plan", "finish")]
        chosen[name] = tools
        if res.request:
            print(f"\n   heard: {res.request.transcript}")
        if res.water:
            sw = res.water.spray_window
            print(f"   water: {res.water.decision} | {res.water.reason_en} | spray window {sw.start if sw.ok else 'none'}")
        if res.leaf:
            print(f"   leaf: {res.leaf.verdict} {res.leaf.label} | {res.leaf.reason_en}")
        if res.bottle:
            print(f"   bottle: {res.bottle.product_name} -> {res.bottle.product_type}")
        if res.spray:
            print(f"   spray: {res.spray.verdict}")
        if res.reply:
            print(f"   URDU ({res.reply.source}): {res.reply.urdu}")
            print(f"   ENGLISH: {res.reply.english}")
            if res.reply.problems:
                print(f"   reply safety-check problems seen: {res.reply.problems}")
        print(f"   audio {res.audio_url} | marked leaf {res.leaf_marked_url} | log written {res.log_written}")
        if res.warnings:
            print("   warnings:\n     - " + "\n     - ".join(res.warnings))

    print("\n" + "=" * 100)
    print("Tools the AGENT chose (in order):")
    for name, tools in chosen.items():
        print(f"  {name:18s}: {', '.join(tools)}")
    every = ["understand_request", "weather_forecast", "decide_water_and_spray", "check_leaf", "check_bottle",
             "check_spray_match", "append_file", "write_urdu_reply"]
    print("\n  " + " " * 18 + "  ".join(f"{t[:10]:10s}" for t in every))
    for name, tools in chosen.items():
        print(f"  {name:18s}" + "  ".join(f"{('yes' if t in tools else '-'):10s}" for t in every))
    print(f"\nGemini calls in total: {total_calls}")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
