import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    host: "0.0.0.0",
    port: 5173,
    proxy: {
      // Proxy /api to the backend container name on the compose network
      "/api": {
        target: "http://backend:8000",
        rewrite: (path) => path.replace(/^\/api/, "/api"),

        changeOrigin: true,
      },
    },
  },
});
