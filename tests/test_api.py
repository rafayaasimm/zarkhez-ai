"""Tests for backend/main.py (FastAPI) with TestClient. The agent and MCP are faked: no network calls."""

import json

import pytest
from fastapi.testclient import TestClient

from backend import config, main
from backend.agent import mcp
from backend.schemas import AnalyzeResponse, FarmerRequest, LeafResult, Reply, Step

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64
JPG = b"\xff\xd8\xff\xe0" + b"\x00" * 64
WEBM = b"\x1a\x45\xdf\xa3" + b"\x00" * 64
FORM = {"crop": "wheat", "stage": "tillering", "lat": "31.72", "lon": "72.98", "text": "Pani lagaun?"}


@pytest.fixture
def api(monkeypatch, tmp_path):
    """TestClient with temp folders and a fake agent runner. Returns (client, calls)."""
    files, records, demo = tmp_path / "files", tmp_path / "records", tmp_path / "demo"
    files.mkdir()
    demo.mkdir()
    monkeypatch.setattr(config, "FILES_DIR", files)
    monkeypatch.setattr(main, "DEMO_DIR", demo)
    monkeypatch.setattr(mcp, "records_dir", lambda root=None: (records.mkdir(exist_ok=True), records)[1])
    calls = {"inputs": [], "use_agent": [], "raise": False, "mcp": [], "mcp_fail": False}

    async def fake_analyze(inputs, run_id=None, use_agent=True, **kw):
        calls["inputs"].append(inputs)
        calls["use_agent"].append(use_agent)
        if use_agent and calls["raise"]:
            raise RuntimeError("boom")
        return AnalyzeResponse(
            run_id=run_id, mode="adk" if use_agent else "pipeline",
            request=FarmerRequest(transcript=inputs.text or "", wants_water=True, crop=inputs.crop),
            leaf=LeafResult(verdict="confident", label="Wheat___Yellow_Rust", lesion_pct=10.0)
            if inputs.leaf_photo else None,
            reply=Reply(urdu="ابھی پانی نہ لگائیں۔", english="Do not water now."),
            steps=[Step(agent="weather", tool="weather_forecast", via="mcp", detail_en="fake")],
            log_written=True)

    class FakeTs:
        async def close(self):
            pass

    async def fake_call(ts, name, args, safe_to_retry=True):
        if calls["mcp_fail"]:
            raise RuntimeError("server down")
        calls["mcp"].append((name, args))
        from pathlib import Path
        Path(args["path"]).write_text(args["content"], encoding="utf-8")

    monkeypatch.setattr(main.runner, "analyze", fake_analyze)
    monkeypatch.setattr(mcp, "files_toolset", lambda root=None: FakeTs())
    monkeypatch.setattr(mcp, "call_mcp_tool", fake_call)
    client = TestClient(main.app, raise_server_exceptions=False)
    client.paths = {"files": files, "records": records, "demo": demo}
    return client, calls


def assert_friendly(r, status, code):
    assert r.status_code == status, r.text
    err = r.json()["error"]
    assert err["code"] == code and err["message_en"] and err["message_ur"]
    assert "Traceback" not in r.text
    return err


# ------------------------------------------------------------------ health + CORS


def test_health(api):
    client, _ = api
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"
    assert "GOOGLE_API_KEY" not in r.text and "AIza" not in r.text


def test_cors_allows_vite_dev_server(api):
    client, _ = api
    for origin in ("http://localhost:5173", "http://127.0.0.1:5173"):
        r = client.options("/api/analyze", headers={"Origin": origin, "Access-Control-Request-Method": "POST"})
        assert r.headers.get("access-control-allow-origin") == origin
    r = client.options("/api/analyze", headers={"Origin": "http://evil.example", "Access-Control-Request-Method": "POST"})
    assert r.headers.get("access-control-allow-origin") is None


# ------------------------------------------------------------------ analyze


def test_analyze_text_only_saves_the_run(api):
    client, calls = api
    r = client.post("/api/analyze", data=FORM)
    assert r.status_code == 200, r.text
    body = r.json()
    rid = body["run_id"]
    assert body["mode"] == "adk" and body["reply"]["urdu"]
    inp = calls["inputs"][0]
    assert (inp.crop, inp.stage, inp.lat, inp.lon, inp.text) == ("wheat", "tillering", 31.72, 72.98, "Pani lagaun?")
    saved = json.loads((client.paths["files"] / rid / "run.json").read_text(encoding="utf-8"))
    assert saved["response"]["run_id"] == rid and saved["inputs"]["crop"] == "wheat"


def test_analyze_with_photos_and_audio_saves_uploads(api):
    client, calls = api
    files = {"leaf": ("leaf.png", PNG, "image/png"), "bottle": ("b.jpg", JPG, "image/jpeg"),
             "audio": ("note.webm", WEBM, "audio/webm")}
    r = client.post("/api/analyze", data={**FORM, "text": ""}, files=files)
    assert r.status_code == 200, r.text
    inp = calls["inputs"][0]
    assert inp.leaf_photo.endswith("upload_leaf.png") and inp.bottle_photo.endswith("upload_bottle.jpg")
    assert inp.audio_path.endswith("upload_audio.webm") and inp.text is None
    assert r.json()["leaf"]["verdict"] == "confident"


def test_empty_file_part_counts_as_not_sent(api):
    client, calls = api
    r = client.post("/api/analyze", data=FORM, files={"leaf": ("", b"", "application/octet-stream")})
    assert r.status_code == 200, r.text
    assert calls["inputs"][0].leaf_photo is None


def test_agent_crash_falls_back_to_pipeline(api):
    client, calls = api
    calls["raise"] = True
    r = client.post("/api/analyze", data=FORM)
    assert r.status_code == 200
    body = r.json()
    assert body["mode"] == "pipeline" and calls["use_agent"] == [True, False]
    assert any("FALLBACK" in w and "crashed" in w for w in body["warnings"])


def test_missing_location_uses_flagged_default(api):
    client, calls = api
    r = client.post("/api/analyze", data={"crop": "rice", "text": "pani?"})
    assert r.status_code == 200
    assert (calls["inputs"][0].lat, calls["inputs"][0].lon) == config.LOCATIONS["chiniot"]
    assert any("DEFAULT" in w for w in r.json()["warnings"])


def test_leaf_wrong_type_is_friendly(api):
    client, calls = api
    r = client.post("/api/analyze", data=FORM, files={"leaf": ("x.txt", b"hello world", "text/plain")})
    err = assert_friendly(r, 415, "not_an_image")
    assert err["field"] == "leaf" and not calls["inputs"]


def test_leaf_fake_image_bytes_rejected(api):
    client, _ = api
    r = client.post("/api/analyze", data=FORM, files={"bottle": ("x.jpg", b"not really a jpeg", "image/jpeg")})
    assert_friendly(r, 415, "not_an_image")


def test_audio_wrong_type(api):
    client, _ = api
    r = client.post("/api/analyze", data=FORM, files={"audio": ("a.webm", PNG, "audio/webm")})
    assert_friendly(r, 415, "not_audio")


def test_file_over_8_mb(api):
    client, calls = api
    big = PNG + b"\x00" * (main.MAX_UPLOAD_BYTES + 1)
    r = client.post("/api/analyze", data=FORM, files={"leaf": ("big.png", big, "image/png")})
    err = assert_friendly(r, 413, "file_too_large")
    assert err["field"] == "leaf" and not calls["inputs"]


def test_body_over_limit(api, monkeypatch):
    client, _ = api
    monkeypatch.setattr(main, "MAX_BODY_BYTES", 100)
    r = client.post("/api/analyze", data=FORM, files={"leaf": ("a.png", PNG * 3, "image/png")})
    assert_friendly(r, 413, "body_too_large")


@pytest.mark.parametrize("form,code,status", [
    ({**FORM, "crop": "maize"}, "bad_crop", 422),
    ({**FORM, "crop": ""}, "bad_crop", 422),
    ({**FORM, "stage": "flowering"}, "bad_stage", 422),  # a rice stage, not wheat
    ({**FORM, "lat": "abc"}, "bad_location", 422),
    ({**FORM, "lon": "500"}, "bad_location", 422),
    ({**FORM, "text": "   "}, "empty_request", 400),
])
def test_bad_form_fields(api, form, code, status):
    client, calls = api
    assert_friendly(client.post("/api/analyze", data=form), status, code)
    assert not calls["inputs"]


def test_unknown_route_and_method_are_friendly(api):
    client, _ = api
    assert_friendly(client.get("/api/nothing"), 404, "not_found")
    assert_friendly(client.get("/api/analyze"), 405, "bad_input")


def test_unexpected_error_hides_stack_trace(api, monkeypatch):
    client, _ = api

    def explode(*a, **k):
        raise ValueError("secret internal detail")

    monkeypatch.setattr(main, "save_run", explode)
    r = client.post("/api/analyze", data=FORM)
    assert_friendly(r, 500, "server_error")
    assert "secret internal detail" not in r.text


# ------------------------------------------------------------------ report


def test_report_written_via_mcp(api):
    client, calls = api
    rid = client.post("/api/analyze", data=FORM).json()["run_id"]
    r = client.post(f"/api/report/{rid}")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["report_path"].endswith(f"report_{rid}.md")
    assert body["steps"][0]["via"] == "mcp" and body["steps"][0]["tool"] == "write_file"
    name, args = calls["mcp"][0]
    assert name == "write_file" and "Please confirm with your agriculture officer." in args["content"]
    assert "Chiniot (31.7200, 72.9800)" in args["content"]
    asked = calls["inputs"][0].now  # request time, fixed at /api/analyze
    assert asked and f"- Date: {asked.replace('T', ' ')} PKT" in args["content"]
    saved = json.loads((client.paths["files"] / rid / "run.json").read_text(encoding="utf-8"))
    assert saved["response"]["report_path"] == body["report_path"]
    assert saved["response"]["steps"][-1]["tool"] == "write_file"


def test_report_mcp_failure_falls_back_and_flags(api):
    client, calls = api
    rid = client.post("/api/analyze", data=FORM).json()["run_id"]
    calls["mcp_fail"] = True
    body = client.post(f"/api/report/{rid}").json()
    assert body["steps"][0]["via"] == "python" and body["steps"][0]["status"] == "fallback"
    assert any("FALLBACK" in w for w in body["warnings"])
    assert (client.paths["records"] / f"report_{rid}.md").is_file()


@pytest.mark.parametrize("rid", ["nope123", "bad..id", "a b"])
def test_report_unknown_run(api, rid):
    client, _ = api
    r = client.post(f"/api/report/{rid}")
    assert r.status_code == 404 and r.json()["error"]["code"] in ("run_not_found", "not_found")


# ------------------------------------------------------------------ files


def test_files_served(api):
    client, _ = api
    d = client.paths["files"] / "run1"
    d.mkdir()
    (d / "reply.mp3").write_bytes(b"ID3fake")
    r = client.get("/files/run1/reply.mp3")
    assert r.status_code == 200 and r.content == b"ID3fake" and r.headers["content-type"] == "audio/mpeg"
    assert client.head("/files/run1/reply.mp3").status_code == 200


@pytest.mark.parametrize("url", [
    "/files/run1/..%2frun.json", "/files/run1/%2e%2e%2f%2e%2e%2f.env", "/files/..%2f..%2f/.env",
    "/files/run1/run.json", "/files/run1/missing.mp3", "/files/run1/..", "/files/run1/.hidden.mp3",
    "/files/run1/a%5c..%5c..%5c.env", "/files/bad.id/reply.mp3",
])
def test_files_path_traversal_blocked(api, url):
    client, _ = api
    d = client.paths["files"] / "run1"
    d.mkdir()
    (d / "run.json").write_text("{}")
    (client.paths["files"] / ".env").write_text("GOOGLE_API_KEY=x")
    r = client.get(url)
    assert r.status_code == 404 and "GOOGLE_API_KEY" not in r.text


# ------------------------------------------------------------------ demo


def test_demo_saved_run(api):
    client, _ = api
    (client.paths["demo"] / "wheat_wrong_spray.json").write_text(json.dumps({"run_id": "x", "mode": "adk"}))
    r = client.get("/api/demo/wheat_wrong_spray")
    assert r.status_code == 200 and r.json()["run_id"] == "x"
    assert client.get("/api/demo").json() == {"demos": ["wheat_wrong_spray"]}


@pytest.mark.parametrize("name", ["missing", "..%2f..%2f.env", "Bad-Name", "a" * 41])
def test_demo_bad_or_missing_name(api, name):
    client, _ = api
    assert client.get(f"/api/demo/{name}").status_code == 404
