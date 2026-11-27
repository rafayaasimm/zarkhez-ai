// Fixed Urdu + English words for the screen. Plain lookup tables, no logic.

export const CROPS = {
  wheat: { ur: "گندم", en: "Wheat" },
  rice: { ur: "دھان", en: "Rice" },
};

// Same stage names as backend/config.py KC (the API refuses anything else).
export const STAGES = {
  wheat: [
    { id: "sown", ur: "بوائی", en: "Sown" },
    { id: "tillering", ur: "شاخیں", en: "Tillering" },
    { id: "heading", ur: "سٹے نکلنا", en: "Heading" },
    { id: "ripening", ur: "پکنا", en: "Ripening" },
  ],
  rice: [
    { id: "transplanted", ur: "پنیری لگی", en: "Transplanted" },
    { id: "tillering", ur: "شاخیں", en: "Tillering" },
    { id: "flowering", ur: "پھول", en: "Flowering" },
    { id: "ripening", ur: "پکنا", en: "Ripening" },
  ],
};

// Places used when GPS is off or refused. "farm" is the project's own farm spot.
export const PLACES = [
  { id: "farm", ur: "اپنا کھیت", en: "My farm", lat: 31.6011, lon: 73.0358 },
  { id: "chiniot", ur: "چنیوٹ", en: "Chiniot", lat: 31.72, lon: 72.98 },
  { id: "faisalabad", ur: "فیصل آباد", en: "Faisalabad", lat: 31.42, lon: 73.08 },
];

export const WATER = {
  wait: { ur: "ابھی پانی نہ لگائیں، بارش آ رہی ہے", en: "Wait: rain is coming", tone: "info" },
  water_within_2_days: { ur: "دو دن کے اندر پانی لگائیں", en: "Water within 2 days", tone: "warn" },
  no_water_needed: { ur: "ابھی پانی کی ضرورت نہیں", en: "No water needed now", tone: "good" },
};

export const LEAF_VERDICT = {
  confident: { ur: "بیماری کی پہچان", en: "Disease found", tone: "bad" },
  not_sure: { ur: "پکا نہیں کہہ سکتے", en: "Not sure", tone: "warn" },
  retake: { ur: "دوبارہ تصویر لیں", en: "Please retake the photo", tone: "warn" },
  healthy: { ur: "پتا صحت مند ہے", en: "Leaf looks healthy", tone: "good" },
};

export const SPRAY_VERDICT = {
  match: { ur: "صحیح قسم کی دوا ہے", en: "Right type of product", tone: "good" },
  wrong_type: { ur: "یہ سپرے نہ کریں", en: "Do not spray this bottle", tone: "bad" },
  not_needed: { ur: "سپرے کی ضرورت نہیں", en: "No spray needed", tone: "good" },
  need_bottle: { ur: "بوتل کی تصویر بھیجیں", en: "Send a photo of the bottle", tone: "warn" },
  ask_officer: { ur: "زرعی افسر سے پوچھیں", en: "Ask your agriculture officer", tone: "warn" },
};

export const PRODUCT_TYPE = {
  fungicide: { ur: "پھپھوندی مار", en: "Fungicide" },
  insecticide: { ur: "کیڑے مار", en: "Insecticide" },
  herbicide: { ur: "جڑی بوٹی مار", en: "Herbicide" },
  fertilizer: { ur: "کھاد", en: "Fertilizer" },
  unknown: { ur: "معلوم نہیں", en: "Unknown" },
};

// Model labels (id2label style, e.g. "Wheat___Yellow_Rust").
const DISEASE_UR = {
  wheat___yellow_rust: "گندم کی پیلی کنگی",
  wheat___brown_rust: "گندم کی بھوری کنگی",
  wheat___healthy: "صحت مند گندم",
  rice___brown_spot: "دھان کے بھورے دھبے",
  rice___leaf_blast: "دھان کا جھلساؤ",
  rice___healthy: "صحت مند دھان",
};

/** "Wheat___Yellow_Rust" -> {en: "Wheat yellow rust", ur: "..."} */
export function diseaseName(label) {
  if (!label) return { en: "", ur: "" };
  const en = label.replace(/_+/g, " ").trim().toLowerCase().replace(/^./, (c) => c.toUpperCase());
  return { en, ur: DISEASE_UR[label.toLowerCase()] || "" };
}

export const AGENT_NAMES = {
  advisor: "Advisor",
  listener: "Listener",
  weather: "Weather & water",
  leaf: "Leaf check",
  spray: "Spray check",
  app: "App",
};

/** Expected steps shown (clearly labelled) while the real run is in progress. */
export function expectedSteps({ hasVoiceOrText, hasLeaf, hasBottle }) {
  const s = [{ agent: "advisor", tool: "plan", via: "gemini", ur: "منصوبہ بنا رہا ہے" }];
  if (hasVoiceOrText) s.push({ agent: "listener", tool: "understand_request", via: "gemini", ur: "آپ کی بات سمجھ رہا ہے" });
  s.push({ agent: "weather", tool: "weather_forecast", via: "mcp", ur: "موسم دیکھ رہا ہے" });
  if (hasLeaf) s.push({ agent: "leaf", tool: "check_leaf", via: "model", ur: "پتا جانچ رہا ہے" });
  if (hasBottle) s.push({ agent: "spray", tool: "check_bottle", via: "gemini", ur: "بوتل پڑھ رہا ہے" });
  s.push({ agent: "weather", tool: "decide_water_and_spray", via: "python", ur: "پانی اور سپرے کا وقت" });
  s.push({ agent: "advisor", tool: "append_file", via: "mcp", ur: "فارم ریکارڈ لکھ رہا ہے" });
  s.push({ agent: "advisor", tool: "write_urdu_reply", via: "gemini", ur: "اردو جواب لکھ رہا ہے" });
  return s;
}
