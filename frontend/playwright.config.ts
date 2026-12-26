import { defineConfig } from "@playwright/test";
export default defineConfig({
  use: {
    channel: "msedge",
    baseURL: "http://127.0.0.1:8799",
    viewport: { width: 1366, height: 768 },
  },
  workers: 1,
  webServer: {
    command:
      "..\\.venv\\Scripts\\python -m uvicorn backend.main:app --app-dir .. --port 8799",
    env: {
      VOICE_DB: "test-results-db-" + process.pid + ".db",
      PYTHON_DOTENV_DISABLED: "1",
      GROQ_API_KEY: "",
      SARVAM_API_KEY: "",
      VOICE_DEPLOYMENT: "auto",
      MAX_REQUESTS: "",
      MAX_INR: "",
    },
    url: "http://127.0.0.1:8799/api/config",
  },
});
