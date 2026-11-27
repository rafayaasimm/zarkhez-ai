"""Tests for backend/tools/records.py (farm log line + evidence report). Plain Python, no network."""

from backend.schemas import BottleInfo, FarmerRequest, LeafResult, Reply, SprayResult, SprayWindow, WaterResult
from backend.tools import records
from backend.tools.reply import find_doses


def full_args(**kw):
    args = dict(
        run_id="r1", when="2026-11-27 08:00", place="", crop="wheat", stage="tillering", lat=31.72, lon=72.98,
        request=FarmerRequest(transcript="Ye spray theek hai? 50 ml dalun?", wants_leaf=True, wants_spray=True,
                              crop="wheat"),
        water=WaterResult(decision="no_water_needed", reason_en="Enough water.", crop_use_7d_mm=10.0, rain_7d_mm=0.0,
                          spray_window=SprayWindow(start="2026-11-28T07:00", ok=True), source="open-meteo-mcp"),
        leaf=LeafResult(verdict="confident", label="Wheat___Yellow_Rust", category="fungal_disease",
                        model_score=0.91, lesion_pct=12.3, reason_en="Model and Gemini agree."),
        bottle=BottleInfo(product_name="Malathion 57% EC 250 ml", active_ingredient="malathion",
                          product_type="insecticide", label_readable=True),
        spray=SprayResult(verdict="wrong_type", reason_en="Insecticide does not treat a fungus."),
        reply=Reply(urdu="یہ سپرے نہ کریں۔", english="Do not use this spray."),
    )
    args.update(kw)
    return args


def test_place_name_from_coordinates():
    assert records.place_name(31.72, 72.98) == "Chiniot"
    assert records.place_name(31.42, 73.08) == "Faisalabad"
    assert records.place_name(24.86, 67.0) == ""  # Karachi: not a known town
    assert records.place_name(31.0, 73.0, place="My farm") == "My farm"
    assert records.place_name(None, None) == ""


def test_location_text():
    assert records.location_text(31.72, 72.98) == "Chiniot (31.7200, 72.9800)"
    assert records.location_text(24.86, 67.0) == "24.8600, 67.0000"
    assert records.location_text(None, None) == "not given"


def test_log_line_has_every_field_on_one_line():
    line = records.log_line(**full_args())
    assert "\n" not in line and line.startswith("- 2026-11-27 08:00 PKT | run r1 | Chiniot (31.7200, 72.9800)")
    for part in ("wheat tillering", "asked: leaf+spray", "water: no_water_needed", "spray window: 2026-11-28T07:00",
                 "leaf: confident Wheat___Yellow_Rust, damage 12.3 %", "type insecticide", "spray: wrong_type",
                 records.OFFICER_LINE):
        assert part in line, part


def test_log_line_minimal_run():
    line = records.log_line(run_id="r2", when="2026-11-27 08:00", place="", crop="rice", stage="", lat=31.42,
                            lon=73.08)
    assert "Faisalabad" in line and line.endswith(records.OFFICER_LINE)
    assert "leaf:" not in line and "bottle:" not in line


def test_log_line_no_pipe_injection():
    line = records.log_line(**full_args(place="A|B\nC"))
    assert "A/B C" in line


def test_report_has_every_section():
    text = records.report_text(**full_args())
    for part in ("# Zarkhez AI field report (r1)", "- Date: 2026-11-27 08:00 PKT",
                 "- Location: Chiniot (31.7200, 72.9800)", "- Crop: wheat", "- Stage: tillering",
                 "Damaged area (lesion): 12.3 %", "- Verdict: confident", "type insecticide",
                 "- Water advice: no_water_needed", "- Spray window: 2026-11-28T07:00",
                 "Please confirm with your agriculture officer."):
        assert part in text, part


def test_report_has_no_doses_even_when_inputs_have_them():
    text = records.report_text(**full_args())
    line = records.log_line(**full_args())
    assert find_doses(text) == [] and find_doses(line) == []
    assert "[amount removed]" in text  # the farmer's "50 ml" and the bottle's "250 ml"
    assert "Malathion" in text


def test_report_when_nothing_was_checked():
    text = records.report_text(run_id="r3", when="2026-11-27 08:00", place="", crop="rice", stage="")
    assert "No leaf photo was checked." in text and "No bottle photo was checked." in text
    assert "Weather was not checked" in text and "Stage: not given" in text and "Location: not given" in text
    assert records.OFFICER_LINE in text


def test_report_not_sure_says_guess():
    leaf = LeafResult(verdict="not_sure", label="Rice___Brown_Spot", category="unknown", model_score=0.5)
    text = records.report_text(**full_args(leaf=leaf))
    assert "NOT sure" in text and "lesion): not measured" in text


def test_report_accepts_dicts():
    args = full_args()
    for k in ("request", "water", "leaf", "bottle", "spray", "reply"):
        args[k] = args[k].model_dump()
    assert records.report_text(**args) == records.report_text(**full_args())


def test_strip_doses():
    assert records.strip_doses("dalo 2 گرام aur 100 ml") == "dalo [amount removed] aur [amount removed]"
    assert records.strip_doses("rain 5 mm in 7 days") == "rain 5 mm in 7 days"
