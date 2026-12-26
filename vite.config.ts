import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Relative asset URLs are required because Electron loads dist/index.html via file://
export default defineConfig({
  base: "./",
  plugins: [react()],
  server: { port: 5173 }
});
