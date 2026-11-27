"""Phase 0 environment check for Zarkhez AI.

Run from the project root:
    .venv\\Scripts\\python.exe backend\\scripts\\check_env.py

Prints PASS/FAIL for each check and a summary at the end.
Never prints the GOOGLE_API_KEY value.
"""

from __future__ import annotations

import asyncio
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FARM_RECORDS = ROOT / "farm_records"
HF_MODEL_ID = "wambugu71/crop_leaf_diseases_vit"
CHINIOT = (31.72, 72.98)
CALL_TIMEOUT_S = 20  # per CLAUDE.md: every external call has a 20 s timeout
MCP_START_TIMEOUT_S = 180  # first npx run downloads the package, so allow longer

results: list[tuple[str, bool, str]] = []


def record(name: str, ok: bool, detail: str = "") -> bool:
    """Store and print one check result."""
    results.append((name, ok, detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f": {detail}" if detail else ""))
    return ok


def section(title: str) -> None:
    print(f"\n=== {title} ===")


def run_version(cmd: str) -> str | None:
    """Return `<cmd> --version` output, or None if the command is missing or fails."""
    exe = shutil.which(cmd)
    if not exe:
        return None
    try:
        out = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=CALL_TIMEOUT_S)
        text = (out.stdout or out.stderr).strip().splitlines()
        return text[0] if text else ""
    except Exception as exc:  # noqa: BLE001
        return f"error: {exc}"


# ---------------------------------------------------------------- tools
def check_tools() -> None:
    section("Python, ffmpeg, Node")
    v = sys.version_info
    record("Python 3.11", (v.major, v.minor) == (3, 11), f"{sys.version.split()[0]} at {sys.executable}")

    ff = run_version("ffmpeg")
    record("ffmpeg on PATH", bool(ff) and not ff.startswith("error"), ff or "not found on PATH")

    node = run_version("node")
    ok_node = bool(node) and node.startswith("v")
    major_ok = ok_node and int(node.lstrip("v").split(".")[0]) >= 20
    record("node (>= 20)", major_ok, node or "not found on PATH")

    npx = run_version("npx")
    record("npx", bool(npx) and not npx.startswith("error"), npx or "not found on PATH")


# ---------------------------------------------------------------- gemini
def check_gemini() -> None:
    section("Gemini API")
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
    key = os.getenv("GOOGLE_API_KEY", "").strip()
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
    if not record("GOOGLE_API_KEY present", bool(key), "set (value hidden)" if key else "missing from .env"):
        record("Gemini model list", False, "skipped, no key")
        record(f"GEMINI_MODEL '{model}' test call", False, "skipped, no key")
        return

    from google import genai
    from google.genai import types

    client = genai.Client(api_key=key, http_options=types.HttpOptions(timeout=CALL_TIMEOUT_S * 1000))

    try:
        names = []
        for m in client.models.list():
            actions = getattr(m, "supported_actions", None) or []
            if "generateContent" in actions:
                names.append(m.name.removeprefix("models/"))
        record("Gemini model list", bool(names), f"{len(names)} models support generateContent")
        for n in sorted(names):
            print(f"    {n}")
    except Exception as exc:  # noqa: BLE001
        record("Gemini model list", False, f"{type(exc).__name__}: {exc}")

    last_err = ""
    for attempt in (1, 2):  # one retry
        try:
            t0 = time.time()
            resp = client.models.generate_content(model=model, contents="Reply with exactly one word: OK")
            text = (resp.text or "").strip()
            record(f"GEMINI_MODEL '{model}' test call", bool(text), f"reply={text!r} in {time.time() - t0:.1f}s")
            return
        except Exception as exc:  # noqa: BLE001
            last_err = f"{type(exc).__name__}: {exc}"
    record(f"GEMINI_MODEL '{model}' test call", False, last_err[:300])


# ---------------------------------------------------------------- HF model
def check_hf_model() -> None:
    section(f"Hugging Face model {HF_MODEL_ID}")
    try:
        from huggingface_hub import snapshot_download
        from transformers import AutoConfig, AutoModelForImageClassification

        t0 = time.time()
        path = snapshot_download(HF_MODEL_ID)
        files = sorted(p.name for p in Path(path).rglob("*") if p.is_file())
        record("model download", True, f"{len(files)} files in {time.time() - t0:.1f}s at {path}")
        print(f"    files: {files}")

        cfg = AutoConfig.from_pretrained(HF_MODEL_ID)
        model = AutoModelForImageClassification.from_pretrained(HF_MODEL_ID)
        n_params = sum(p.numel() for p in model.parameters())
        record("model loads (transformers, CPU)", True, f"{type(model).__name__}, {n_params:,} params")

        print(f"    id2label ({len(cfg.id2label)} classes):")
        for idx in sorted(cfg.id2label, key=int):
            print(f"      {idx}: {cfg.id2label[idx]!r}")
        record("id2label read", bool(cfg.id2label), f"{len(cfg.id2label)} labels")
    except Exception as exc:  # noqa: BLE001
        record("model download/load", False, f"{type(exc).__name__}: {exc}")


# ---------------------------------------------------------------- MCP
async def list_mcp_tools(name: str, args: list[str]) -> None:
    """Start one MCP server over stdio, list its tools with parameters, then stop it."""
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    npx = shutil.which("npx")
    if not npx:
        record(f"MCP {name}", False, "npx not found on PATH")
        return
    params = StdioServerParameters(command=npx, args=args)

    async def _run() -> list:
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                return (await session.list_tools()).tools

    try:
        t0 = time.time()
        tools = await asyncio.wait_for(_run(), timeout=MCP_START_TIMEOUT_S)
        record(f"MCP {name}", bool(tools), f"{len(tools)} tools in {time.time() - t0:.1f}s, server stopped")
        for t in tools:
            # mcp >= 2 uses snake_case `input_schema`; older versions use `inputSchema`
            schema = getattr(t, "input_schema", None) or getattr(t, "inputSchema", None) or {}
            props = schema.get("properties", {})
            required = set(schema.get("required", []))
            plist = ", ".join(
                f"{p}{'*' if p in required else ''}:{(s or {}).get('type', '?')}" for p, s in props.items()
            )
            print(f"    - {t.name}({plist})")
    except Exception as exc:  # noqa: BLE001
        record(f"MCP {name}", False, f"{type(exc).__name__}: {exc}")


def check_mcp() -> None:
    section("MCP servers (* = required parameter)")
    FARM_RECORDS.mkdir(exist_ok=True)
    asyncio.run(list_mcp_tools("Open-Meteo", ["-y", "-p", "open-meteo-mcp-server", "open-meteo-mcp-server"]))
    asyncio.run(
        list_mcp_tools("file-system", ["-y", "@modelcontextprotocol/server-filesystem", str(FARM_RECORDS)])
    )


# ---------------------------------------------------------------- Open-Meteo REST
def check_open_meteo_rest() -> None:
    section("Open-Meteo REST (Chiniot)")
    import httpx

    lat, lon = CHINIOT
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": "et0_fao_evapotranspiration,precipitation_sum,wind_speed_10m_max",
        "hourly": "precipitation,precipitation_probability,wind_speed_10m",
        "timezone": "Asia/Karachi",
        "forecast_days": 7,
    }
    last_err = ""
    for _ in (1, 2):  # one retry
        try:
            r = httpx.get("https://api.open-meteo.com/v1/forecast", params=params, timeout=CALL_TIMEOUT_S)
            r.raise_for_status()
            d = r.json()["daily"]
            record("Open-Meteo forecast", True, f"{len(d['time'])} days, {len(r.json()['hourly']['time'])} hourly rows")
            print("    date        ET0 mm  rain mm  max wind km/h")
            for i, day in enumerate(d["time"]):
                print(
                    f"    {day}  {d['et0_fao_evapotranspiration'][i]:6}  "
                    f"{d['precipitation_sum'][i]:7}  {d['wind_speed_10m_max'][i]:6}"
                )
            return
        except Exception as exc:  # noqa: BLE001
            last_err = f"{type(exc).__name__}: {exc}"
    record("Open-Meteo forecast", False, last_err)


def main() -> int:
    print(f"Zarkhez AI environment check, project root {ROOT}")
    check_tools()
    check_gemini()
    check_hf_model()
    check_mcp()
    check_open_meteo_rest()

    failed = [r for r in results if not r[1]]
    section("Summary")
    print(f"{len(results) - len(failed)} PASS, {len(failed)} FAIL")
    for name, _, detail in failed:
        print(f"  FAIL {name}: {detail}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
