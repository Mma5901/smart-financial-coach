// Vite configuration for the React dev server and build.
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Simple Vite config for the React demo.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173
  }
});
