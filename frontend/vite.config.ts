import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";

// En développement, /api est proxifié vers Django : même origine => cookies de session et CSRF sans CORS.
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "");
  return {
    plugins: [react()],
    server: {
      host: "0.0.0.0",
      port: 5173,
      proxy: { "/api": env.VITE_API_PROXY_TARGET || "http://127.0.0.1:8000" },
    },
    test: { environment: "node" },
  };
});
