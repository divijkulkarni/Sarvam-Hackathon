# Baseline • 23 December 2026

Original Sarvam-Hackathon checkout, Windows 10.0.26100.4061, main d1e9d78e12724dc7df9445802b475ba5ecebcfa6 tracking origin/main (github.com/divijkulkarni/Sarvam-Hackathon). Separate Documents checkout unused. No applicable AGENTS.md. Modified .gitignore, app files untracked including backend, frontend, scripts, Docker, CI, example and docs. Ignored .env, WAV, .venv, caches, DBs, reports, dependencies and builds. Original standalone test tracked.

Python 3.14.7 venv, 3.13 and 3.12 installed. pip check clean. Node 26.7.0, npm 11.13.0, Edge Playwright, Docker 29.10.2. FFmpeg from imageio-ffmpeg, absent on PATH. React/Vite served by FastAPI, two worker threads, REST adapter, SQLite JSON records. No ESLint or Python type checker configured.

Isolated setup.ps1 passed in path with spaces from requirements and npm lock. Premature test during install failed on missing FastAPI. After setup 19 pytest passed in 5.12s with Starlette HTTPX warning. Backend including tests 463/517 statements and 113/154 branches. Edge desktop, mobile and dataset/trim passed in 15.3s. Ruff, Prettier, TypeScript, production build, Docker build and Compose config passed. Lucide directive warnings. Missing export content, boundary, time/unit, format, hardware and provider recovery evidence.

## Corrective sprint baseline

Clean main d4ce4d49c5526ac57205af8b0b904126d241864f. Windows test.ps1 passed 129 backend and 14 browser tests, no skips. Ruff, Prettier, TypeScript, Vite and pip check passed. Existing warnings include Starlette TestClient deprecation and Lucide client directives. No provider calls.
