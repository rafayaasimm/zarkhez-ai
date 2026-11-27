"""All Pydantic models shared by the Zarkhez AI backend.

Each module returns one of these models. Later phases add more models here
(LeafCheck, WaterResult, ...); Phase 1 only needs the disease prediction.
"""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field

Crop = Literal["wheat", "rice"]
DiseaseCategory = Literal["fungal_disease", "healthy", "not_a_leaf", "other_crop", "unknown"]


class LabelScore(BaseModel):
    """One model label with its probability."""

    label: str
    score: float


class DiseasePrediction(BaseModel):
    """Output of tools.disease.predict (CLAUDE.md section 5.1).

    - top_label / top_score: best label over ALL model classes (full softmax).
    - top3: the three best labels over all classes.
    - crop_of_top: crop parsed from top_label (wheat, rice, corn, potato, none).
    - category: category of top_label.
    - in_crop_label / in_crop_score: best label when the scores are renormalised
      over only the farmer's crop classes (e.g. the 3 wheat classes).
    - raw_scores: full softmax, label -> probability.
    - error: set only when the model could not run; then everything else is a
      safe "unknown" fallback and the caller must add a warning.
    """

    top_label: str
    top_score: float
    top3: list[LabelScore] = Field(default_factory=list)
    crop_of_top: str = "none"
    category: DiseaseCategory = "unknown"
    in_crop_label: str = "unknown"
    in_crop_score: float = 0.0
    raw_scores: dict[str, float] = Field(default_factory=dict)
    tta: bool = False
    crop_mode: str = "full"
    error: Optional[str] = None


# ------------------------------------------------------------------ Phase 2: leaf check

LeafVerdict = Literal["confident", "not_sure", "retake", "healthy"]
CropSeen = Literal["wheat", "rice", "other", "unknown"]


class LeafMeasure(BaseModel):
    """Output of tools.leaf.measure (CLAUDE.md section 5.2).

    lesion_pct = yellow/brown pixels as a % of leaf pixels (green + yellow/brown),
    after ignoring background (grey, white, black). None when it could not run.
    """

    lesion_pct: Optional[float] = None
    marked_image_path: Optional[str] = None
    leaf_pixels: int = 0
    error: Optional[str] = None


class LeafCheck(BaseModel):
    """Output of tools.leaf.gemini_check (section 5.3): Gemini's second opinion.

    chosen_label is one of the candidate labels given to Gemini, or 'none'.
    error is set only on the flagged fallback (Gemini failed or timed out).
    """

    is_leaf: bool = False
    photo_ok: bool = False
    crop_seen: CropSeen = "unknown"
    looks_sick: bool = False
    chosen_label: str = "none"
    confidence: float = 0.0
    retake_hint_en: str = ""
    error: Optional[str] = None


class LeafResult(BaseModel):
    """Output of tools.leaf.decide_leaf (section 5.4 and the leaf rules in section 6).

    label is the model's best in-crop label (shown as a guess when not_sure),
    'none' for retake. category is what the spray check uses; for not_sure it
    is 'unknown' so the spray check sends the farmer to the officer.
    """

    verdict: LeafVerdict
    label: str = "none"
    category: DiseaseCategory = "unknown"
    model_score: float = 0.0
    lesion_pct: Optional[float] = None
    reason_en: str = ""


# ------------------------------------------------------------------ Phase 3: weather and water

WaterDecision = Literal["wait", "water_within_2_days", "no_water_needed"]


class DayWeather(BaseModel):
    """One forecast day in our internal shape (any missing value is None)."""

    date: str  # YYYY-MM-DD, local time
    rain_mm: Optional[float] = None
    rain_prob: Optional[float] = None  # max hourly probability that day, %
    et0_mm: Optional[float] = None  # FAO-56 reference evapotranspiration
    wind_max_kmh: Optional[float] = None
    tmax_c: Optional[float] = None


class HourWeather(BaseModel):
    """One forecast hour in our internal shape."""

    time: str  # YYYY-MM-DDTHH:MM, local time
    rain_mm: Optional[float] = None
    rain_prob: Optional[float] = None
    wind_kmh: Optional[float] = None


class Forecast(BaseModel):
    """Output of tools.weather.normalise: one shape for MCP and direct responses.

    source: open-meteo-rest | open-meteo-mcp | sample-offline | none.
    warnings: set when this is not a live forecast or parts are missing.
    """

    latitude: Optional[float] = None
    longitude: Optional[float] = None
    timezone: str = "Asia/Karachi"
    source: str = "none"
    days: list[DayWeather] = Field(default_factory=list)
    hours: list[HourWeather] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class DayWater(BaseModel):
    """One row of the water table shown to the farmer."""

    date: str
    rain_mm: float
    rain_prob: Optional[float] = None
    et0_mm: float
    kc: float
    crop_use_mm: float
    wind_max_kmh: Optional[float] = None
    tmax_c: Optional[float] = None


class SprayWindow(BaseModel):
    """First safe hour to start spraying (section 6), or ok=False with the reason."""

    start: Optional[str] = None  # YYYY-MM-DDTHH:MM local
    ok: bool = False
    reason_en: str = ""


class WaterResult(BaseModel):
    """Output of tools.weather.water_and_spray (section 5.5)."""

    decision: WaterDecision
    reason_en: str
    crop: str = ""
    stage: str = ""
    kc: float = 0.0
    crop_use_7d_mm: float = 0.0
    rain_3d_mm: float = 0.0
    rain_7d_mm: float = 0.0
    net_mm: float = 0.0
    first_rain_day: Optional[str] = None
    days_since_water: Optional[int] = None  # from the farmer; None = unknown (7-day rule used)
    soil_used_mm: Optional[float] = None  # estimated use since last watering + next 2 days - rain
    days: list[DayWater] = Field(default_factory=list)
    spray_window: SprayWindow = Field(default_factory=SprayWindow)
    source: str = "none"
    warnings: list[str] = Field(default_factory=list)


# ------------------------------------------------------------------ Phase 4: bottle and spray

ProductType = Literal["fungicide", "insecticide", "herbicide", "fertilizer", "unknown"]
SprayVerdict = Literal["match", "wrong_type", "not_needed", "need_bottle", "ask_officer"]


class BottleInfo(BaseModel):
    """Output of tools.bottle.read_bottle (section 5.6).

    product_name / active_ingredient are copied from the label as printed
    (None when not visible). product_name_roman is the printed name written in
    Roman Urdu (a transliteration, never a new name); the Urdu reply and voice
    use it later. active_ingredient keeps the names only, any
    strength or amount is removed (no numbers about chemicals, section 6 safety).
    product_type is decided in plain code from the type words Gemini copied
    off the label, then from known active ingredients, then Gemini's guess.
    type_source says which of these decided it.
    error is set only on the flagged fallback (photo or Gemini failed).
    """

    product_name: Optional[str] = None
    product_name_urdu: Optional[str] = None  # Urdu-script name copied from the label, if one is printed
    product_name_roman: Optional[str] = None  # the printed name in Roman Urdu (for the reply / TTS)
    active_ingredient: Optional[str] = None
    product_type: ProductType = "unknown"
    label_readable: bool = False
    type_words_seen: list[str] = Field(default_factory=list)
    type_source: Literal["label_words", "ingredient", "gemini", "none"] = "none"
    warnings: list[str] = Field(default_factory=list)
    error: Optional[str] = None


class SprayResult(BaseModel):
    """Output of tools.spray.check_spray (section 5.7).

    needed_type: product type the problem calls for (from spray_rules.json),
    None when no spray is needed or the problem is unknown.
    officer_line: True when the reply must say "follow the label and confirm
    with your agriculture officer" (every verdict that involves a spray).
    """

    verdict: SprayVerdict
    reason_en: str
    category: str = "unknown"
    product_type: Optional[str] = None
    needed_type: Optional[str] = None
    officer_line: bool = True


# ------------------------------------------------------------------ Phase 5: listener

Language = Literal["urdu", "punjabi", "roman_urdu", "english", "mixed", "unknown"]
RequestSource = Literal["gemini_audio", "gemini_text", "keywords", "photos"]


class FarmerRequest(BaseModel):
    """Output of tools.listen.understand (CLAUDE.md section 5.8).

    transcript: what the farmer said or typed, in the script he used
    (Urdu/Punjabi in Urdu script, Roman Urdu in Latin letters). Empty when
    there was no voice note and no text.
    wants_*: which helpers the boss agent should call. Plain code also sets
    wants_leaf / wants_spray when a leaf / bottle photo was sent.
    crop: the farmer's crop. The crop picked on the screen (crop_hint) wins;
    a different crop heard in the voice note only adds a warning.
    days_since_water: days since the field was last watered, only if the
    farmer said it (used by weather.water_and_spray), else None.
    source: what decided the intent (Gemini on audio / text, the keyword
    fallback, or only the photos). error is set only on a flagged fallback.
    """

    transcript: str = ""
    language: Language = "unknown"
    wants_water: bool = False
    wants_leaf: bool = False
    wants_spray: bool = False
    crop: Optional[Crop] = None
    summary_en: str = ""
    days_since_water: Optional[int] = None
    source: RequestSource = "photos"
    warnings: list[str] = Field(default_factory=list)
    error: Optional[str] = None


# ------------------------------------------------------------------ Phase 6: reply and voice

ReplySource = Literal["gemini", "gemini_retry", "template"]


class Reply(BaseModel):
    """Output of tools.reply.write_reply (CLAUDE.md section 5.9).

    urdu: at most 3 short sentences in Urdu script. english: the same in English.
    source: gemini (first answer passed the safety check), gemini_retry (second
    answer passed), template (fixed sentences from plain code; Gemini failed or
    broke a rule twice). problems: the safety-check failures that were seen on
    the way (empty when the first Gemini answer was fine).
    """

    urdu: str
    english: str
    source: ReplySource = "template"
    problems: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    error: Optional[str] = None


class VoiceResult(BaseModel):
    """Output of tools.voice.speak_detail: the mp3 path (None on failure) and the voice used."""

    path: Optional[str] = None
    voice: Optional[str] = None
    warnings: list[str] = Field(default_factory=list)
    error: Optional[str] = None


# ------------------------------------------------------------------ Phase 8: boss agent, pipeline, response

StepVia = Literal["mcp", "python", "gemini", "model"]
StepStatus = Literal["ok", "fallback", "error", "skipped", "blocked"]


class Step(BaseModel):
    """One line of the step log shown on screen (CLAUDE.md section 8.6).

    by: who ran the step: 'adk' = the boss agent chose this tool call,
    'pipeline' = the fixed-order fallback ran it, 'app' = plain app code
    (checks before/after the agent).
    """

    agent: str
    tool: str
    via: StepVia
    status: StepStatus = "ok"
    detail_en: str = ""
    ms: int = 0
    by: Literal["adk", "pipeline", "app"] = "adk"


class RunInputs(BaseModel):
    """What the farmer's phone sent for one run (files already saved on disk).

    lat/lon: farm location. place: a name for the log (e.g. Chiniot).
    report_approved: True only when the farmer said yes to the evidence report.
    now: optional fixed local time (tests); None = current Pakistan time.
    """

    crop: Crop
    stage: str = ""
    lat: float
    lon: float
    place: str = ""
    audio_path: Optional[str] = None
    text: Optional[str] = None
    leaf_photo: Optional[str] = None
    bottle_photo: Optional[str] = None
    report_approved: bool = False
    now: Optional[str] = None  # "YYYY-MM-DDTHH:MM" local


class AnalyzeResponse(BaseModel):
    """Output of a full run (CLAUDE.md section 5.11)."""

    run_id: str
    request: Optional[FarmerRequest] = None
    water: Optional[WaterResult] = None
    leaf: Optional[LeafResult] = None
    bottle: Optional[BottleInfo] = None
    spray: Optional[SprayResult] = None
    reply: Optional[Reply] = None
    audio_url: Optional[str] = None
    leaf_marked_url: Optional[str] = None
    log_written: bool = False
    report_path: Optional[str] = None
    steps: list[Step] = Field(default_factory=list)
    mode: Literal["adk", "pipeline"] = "adk"
    gemini_calls: int = 0  # all Gemini requests in this run (agent turns + tool calls, retries included)
    warnings: list[str] = Field(default_factory=list)
