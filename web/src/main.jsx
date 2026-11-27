import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App.jsx";
// Self-hosted fonts (no Google Fonts call): Nastaliq for Urdu, Instrument Serif for accents; English uses the phone's own sans font (lighter).
import "@fontsource/noto-nastaliq-urdu/400.css";
import "@fontsource/instrument-serif/latin-400-italic.css";
import "./styles.css";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <App />
  </StrictMode>
);
