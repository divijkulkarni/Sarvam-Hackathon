# <img src="frontend/public/voicebench.svg" width="36" alt=""> VoiceBench AI

[![License: MIT](https://img.shields.io/badge/License-MIT-6454ca.svg)](LICENSE)

**Find where speech AI breaks.**

VoiceBench AI benchmarks Sarvam AI transcription across Indian languages, code-mixed speech and controlled noise. Maintained by [Divij Rahul Kulkarni](https://github.com/divijkulkarni/Sarvam-Hackathon).

[QA verdict and evidence](docs/qa/10_FINAL_TEST_REPORT.md) · [109-feature inventory](docs/qa/02_FEATURE_VERIFICATION.md)

A clean transcript can hide a costly mistake. Replay one utterance under controlled interference, check the words that changed, and compare a second configuration against the same reference.

![Desktop preview](frontend/docs-home.png)

## Run locally

Use Python 3.14, Node 24 or 26 with npm, Windows PowerShell and Edge. In the repository root run

```powershell
.\setup.ps1
.\start.ps1
```

Setup installs the locked Python packages in .venv and runs npm ci and the production build. Skip setup on an already built checkout. Start serves both the UI and API at http://127.0.0.1:8765. Stop with Ctrl+C. Use .\start.ps1 -Port 8766 if the default port is occupied. Set VOICE_PORT for Compose. On other platforms create a Python venv, install backend/requirements.txt, run npm ci and npm run build inside frontend, then run `python -m uvicorn backend.main:app --port 8765` from the root.

Choose **Explore Demo** for an offline illustration. Sample runs use fixed Hinglish responses regardless of the audio. Only Live sends audio to Sarvam. If .env is absent, copy .env.example once, edit SARVAM_API_KEY locally and restart. Never paste secrets into the UI. Set MAX_INR, MAX_REQUESTS, RATE_INR and TIMEOUT there. Defaults are ₹3 per run, ten conditions, ₹0.49/min and 45 s per network operation. Estimates assume proportional billing and exclude taxes. These caps are per job, not account limits.

1. Choose Studio, then upload or record up to 30 seconds. Inspect levels. Use Trim for a shorter region.
2. Enter a verified matching reference. Select Live, review charges and confirm. Without a reference the result is transcription only.
3. Use Stress Lab to select levels. Preview a condition, check the estimate, then run. Select a result row to inspect edits.
4. Improve & retest pins the current result. Change one setting and run again. History also supports pinning before replay.
5. For multiple recordings choose settings in Studio, add short clips in Datasets, edit labels and export JSON. Reimport labels against identical filenames. Each clip creates a separate history entry. The batch stops on a failure.
6. Export JSON for full available details, CSV for numeric data, Markdown for a summary or Print / PDF using the browser.

## Design

```mermaid
flowchart LR
  UI[React + TypeScript] --> API[FastAPI]
  API --> Audio[FFmpeg + NumPy]
  Audio --> Pool[Two worker threads]
  Pool --> Live[Sarvam REST]
  Pool --> Sample[Offline fixtures]
  Live --> Metrics[RapidFuzz + Unicode]
  Sample --> Metrics
  Metrics --> DB[(SQLite)]
  DB --> UI
```

See [methodology](docs/methodology.md), [API and deployment](docs/api.md), [demo and pitch](docs/demo-script.md), [verification and limitations](IMPLEMENTATION_STATUS.md) and [roadmap](ROADMAP.md).

## Privacy and operations

Local, single-user use only. The browser posts audio to your local FastAPI server for analysis. Multipart uploads may spool temporarily to disk. Live sends converted WAV audio, hints and settings to Sarvam. No reference is included in provider requests. Review the provider's terms for retention. VoiceBench does not archive recordings. Full job results stay in server memory for about ten minutes. A background sweep runs every ten seconds. The browser can hold recordings and results until closed or refreshed. SQLite stores metrics, settings, names and comparison hashes by default. Use neutral run names. Retention opt-in stores text and annotations. History deletes individual saved runs. Protect your exports and manifests. Save them under private/ or reports/ outside tracked files.

Run .\test.ps1 for backend tests, Ruff, frontend formatting, type check, build and Edge workflows. Browser tests require a local sample.wav of 2–30 s with audible signal for noise scenarios. CI uses a nonzero constant PCM test buffer for the mixer. It contains no speech. No paid test is required.

For microphone failures use localhost, grant site and Windows audio permission, then refresh. For decoding failures export a PCM WAV, verify imageio-ffmpeg is installed and check antivirus restrictions on its bundled executable. When rate limited wait before retrying and check usage for interrupted requests.

## License

Copyright (c) 2026 Divij Rahul Kulkarni. Original VoiceBench AI code is available under the [MIT License](LICENSE).

Inter is distributed under the SIL Open Font License. Lucide uses ISC and includes Feather icons under MIT. React and Vite use MIT. See [third-party notices](THIRD_PARTY_NOTICES.md) for the bundled notices, Python dependency inventory, FFmpeg and libsndfile terms, and the standalone Sarvam SDK caveat. No external recordings or datasets are included.
