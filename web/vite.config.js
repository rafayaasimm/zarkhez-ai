// Vite config for the Zarkhez AI web app.
// The app calls the API with relative URLs (/api/..., /files/...).
//   npm run dev      -> http://localhost:5173, proxies to the FastAPI app on 127.0.0.1:8000
//   npm run dev:lan  -> https://<your-pc-ip>:5173 for a phone on the same Wi-Fi.
//                       HTTPS (self-signed) is needed because phones only allow the
//                       microphone and GPS on secure pages. Accept the warning once.
//   npm run build    -> web/dist, which FastAPI serves at "/" (production).
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import basicSsl from "@vitejs/plugin-basic-ssl";

const API = process.env.ZARKHEZ_API || "http://127.0.0.1:8000";

// Start downloading the Urdu Nastaliq font at once (in parallel with the app code), so Urdu text
// shows in Nastaliq sooner on slow phone connections.
const preloadUrduFont = {
  name: "preload-urdu-font",
  transformIndexHtml: {
    order: "post",
    handler(html, ctx) {
      const font = Object.keys(ctx.bundle || {}).find((f) => /noto-nastaliq-urdu-arabic-400-normal.*\.woff2$/.test(f));
      if (!font) return html;
      return [{ tag: "link", attrs: { rel: "preload", href: `/${font}`, as: "font", type: "font/woff2", crossorigin: "" }, injectTo: "head" }];
    },
  },
};

export default defineConfig(({ mode }) => ({
  plugins: [react(), preloadUrduFont, ...(mode === "lan" ? [basicSsl()] : [])],
  server: {
    proxy: {
      "/api": { target: API, changeOrigin: true },
      "/files": { target: API, changeOrigin: true },
    },
  },
  build: { outDir: "dist", sourcemap: false, chunkSizeWarningLimit: 900 },
}));
