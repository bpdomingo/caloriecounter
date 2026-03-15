import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/profile": "http://localhost:8000",
      "/goals": "http://localhost:8000",
      "/meals": "http://localhost:8000",
      "/totals": "http://localhost:8000",
      "/trends": "http://localhost:8000",
      "/workouts": "http://localhost:8000",
      "/uploads": "http://localhost:8000"
    }
  }
});
