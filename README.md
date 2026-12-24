# <img src="frontend/public/voicebench.svg" width="36" alt=""> VoiceBench AI

**Find where speech AI breaks.**

Benchmark speech recognition against the way India speaks.

[![MIT License](https://img.shields.io/badge/License-MIT-6454ca.svg)](LICENSE)
[![Offline checks](https://github.com/divijkulkarni/Sarvam-Hackathon/actions/workflows/check.yml/badge.svg)](https://github.com/divijkulkarni/Sarvam-Hackathon/actions/workflows/check.yml)
[![Python](https://img.shields.io/badge/Python-3.14-3776AB.svg)](backend/requirements.txt)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688.svg)](backend/main.py)
[![React](https://img.shields.io/badge/React-19-087EA4.svg)](frontend/package.json)
[![TypeScript](https://img.shields.io/badge/TypeScript-7-3178C6.svg)](frontend/tsconfig.json)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED.svg)](docker-compose.yml)
[![Sarvam AI](https://img.shields.io/badge/Sarvam_AI-Saaras-E85C27.svg)](backend/provider.py)

A multilingual speech AI evaluation platform for benchmarking transcription accuracy, acoustic robustness, code-mixed speech and critical information preservation across Indian languages.

![VoiceBench AI landing page](frontend/docs-home.png)

## Why benchmark the same clip twice?

In the Hinglish sample, losing *mat* in *cancel mat karna* reverses the instruction. A single aggregate error rate can hide that change. VoiceBench AI lets you replay a clip under controlled noise, inspect the changed words and compare a second configuration against the same reference.

## Try the offline demo

1. [Start the app](#installation) and choose **Explore Demo**. No key or recording is required.
2. Select a noise condition. Inspect the transcript alignment and the failure fingerprint. Switch between WER and CER.
3. Export JSON for the available run details, CSV for condition metrics, Markdown for a summary or Print / PDF through your browser.

**Sample** uses fixed illustrative Hinglish responses even when you upload different audio. Its scores demonstrate the interface. Only **Live** measures Sarvam AI performance.

<details>
<summary>Mobile Benchmark Studio</summary>

<img src="frontend/mobile.png" width="320" alt="Mobile audio upload and recording controls">

</details>

## Benchmark workflow

| Tool | What you can do |
| --- | --- |
| Benchmark Studio | Record or upload audio, check silence and clipping, trim a region and supply a verified reference. |
| Speech Stress Lab | Preview transformations and measure accuracy against a chosen failure threshold. |
| Results and local analyst | Inspect word edits, frequent confusions, digit changes, critical phrases and annotated language switches. These are rule-based review cues. |
| Comparison and history | Pin a run, change one setting and retest. Check that reference, audio and scoring settings match before drawing conclusions. |
| Dataset builder | Attach labels to clips, export a JSON manifest and reimport it against matching filenames. Each clip gets its own history entry. A failure stops the batch. |

## Installation

### Windows PowerShell

Use Python 3.14, Node.js 24 with npm and Microsoft Edge for browser tests. From the repository root run

```powershell
.\setup.ps1
.\start.ps1
```

Setup installs the pinned backend dependencies in `.venv`, runs `npm ci` and builds the frontend. Open [VoiceBench AI](http://127.0.0.1:8765) or the [interactive API](http://127.0.0.1:8765/docs). Use `.\start.ps1 -Port 8766` if needed. Stop with Ctrl+C.

### Manual backend and frontend startup

In an activated Python 3.14 virtual environment, run these commands from the root. FastAPI serves the compiled React frontend on the same port. Rebuild after editing frontend files.

```sh
python -m pip install -r backend/requirements.txt
npm --prefix frontend ci
npm --prefix frontend run build
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8765
```

### Docker

With Docker Desktop and Compose running, use `docker compose up --build`. The service binds to loopback and persists SQLite in a named volume. Set `VOICE_PORT` to change the host port. Use `docker compose down` to stop it.

### Optional live configuration

Copy [.env.example](.env.example) to `.env` only if that file does not exist. Edit locally and restart. Keep credentials out of the browser, logs and commits.

| Setting | Default | Purpose |
| --- | --- | --- |
| `SARVAM_API_KEY` | Empty | Enables authenticated calls after explicit approval |
| `MAX_INR` | Unset | Optional positive estimated INR ceiling per job |
| `MAX_REQUESTS` | Unset | Optional positive integer request cap per job |
| `VOICE_DEPLOYMENT` | auto | Direct loopback is personal. Set protected for any shared or proxied service. |
| `RATE_INR` | 0.49 | Local estimate per minute in INR |
| `TIMEOUT` | 45 | Network operation timeout in seconds |

Review the estimate before confirming Live. Estimates assume proportional billing and omit taxes. Check actual usage in your provider account, especially after interruptions. Direct local use with `start.ps1` has no default VoiceBench spending or request quota. Leave both optional limits unset or blank and restart. Explicit values in older .env files still apply. Sarvam credit, rate and format limits continue to apply.

Protected deployments default to 10 requests and ₹3 per job. The packaged Docker bridge uses protected defaults unless you explicitly select `VOICE_DEPLOYMENT=private-compose` in a private installation bound to host loopback. See [usage policy](docs/api.md#usage-policy) before sharing any service.

## Architecture

```mermaid
flowchart LR
  UI[React and TypeScript] -->|Upload and poll| API[FastAPI]
  API --> Decode[FFmpeg and SoundFile]
  Decode --> Mix[NumPy transformations]
  Mix --> Jobs[Local workers]
  Jobs -->|Live via HTTPX| Sarvam[Sarvam AI REST]
  Jobs -->|Sample| Fixture[Fixed transcripts]
  Sarvam --> Score[RapidFuzz and Unicode scoring]
  Fixture --> Score
  Score --> DB[(SQLite history)]
  Score --> API
  DB --> API
  API --> UI
```

### Sarvam AI and local API

The [provider](backend/provider.py) sends mono 16 kHz WAV to Sarvam's speech-to-text endpoint. Choose `saaras:v4` or `saaras:v3` and one of `transcribe`, `verbatim`, `codemix`, `translit` or `translate`. The v4 client accepts up to 50 comma-separated keyterms of up to 64 characters each.

Use `GET /api/config` for capabilities, `POST /api/inspect` for audio checks and `POST /api/preview` for transformations. Submit a multipart file and JSON settings to `POST /api/runs`, then poll `GET /api/runs/{id}`. See the [API guide](docs/api.md) for cancellation, history and examples.

### Languages and audio

The client offers automatic detection and 23 language choices. These cover Assamese, Bengali, Bodo, Dogri, English, Gujarati, Hindi, Kannada, Kashmiri, Konkani, Maithili, Malayalam, Manipuri, Marathi, Nepali, Odia, Punjabi, Sanskrit, Santali, Sindhi, Tamil, Telugu and Urdu. Provider support depends on the model and mode.

Upload up to 12 MB and 0.1–30 seconds. The decoder accepts WAV, FLAC, MP3, Ogg, Matroska, WebM, MOV, MP4, M4A, 3GP, 3G2, MJ2 and AAC, subject to codec availability. For decoding failures, try PCM WAV. For microphone access, grant site and OS permissions on localhost.

## Measurement protocol

New reports open in normalized mode. Choose **Evaluation metric** to compare strict or enhanced results using the same recording. Enhanced scoring recognizes selected multilingual numbers, currency forms and Roman–Devanagari pairs. Inspect the original text when a script warning appears. A low enhanced score alone cannot prove that the meaning survived. See the [versioned evaluation rules and export units](docs/methodology.md#multilingual-comparison-v1).

History preserves the original scores. Reupload audio for a new run when retest is unavailable. For a clean PDF disable **Headers and footers** in the browser print dialog.

Use a checked reference in the target script. Blank references and translations are unscored. Strict scoring preserves case and Unicode code points. Normalized scoring applies NFC, case folding and whitespace handling with configurable digit, punctuation and filler rules.

| Metric | Formula |
| --- | --- |
| Word error rate (WER) | (word substitutions + deletions + insertions) / reference word count |
| Character error rate (CER) | (character substitutions + deletions + insertions) / reference code point count |
| Real-time factor (RTF) | provider latency in seconds / submitted audio duration in seconds |

Multiply error ratios by 100 for percentages. Insertions can push them above 100%. Micro WER pools counts, while macro WER weights scored clips equally. Latency includes network waits and connection retries. Sample latency is unavailable.

### Speech Stress Lab

Compare clean audio with seeded white or pink noise at 30, 20, 15, 10, 5 or 0 dB. Target noise RMS equals full-clip RMS divided by `10^(SNR/20)`. The mixer rescales peaks uniformly when necessary. Speed changes, telephone filtering, low gain and clipping are separate conditions.

The observed breaking point is the first scored clean or descending SNR condition above the WER limit (default 25%). A preceding pass bounds the interval. Missing data cannot prove a crossing. See the [measurement protocol](docs/methodology.md) for normalization, repeatability and interpretation.

## Testing

Run `.\test.ps1` after setup. It runs pytest, Ruff, Prettier, TypeScript, the production build and Playwright workflows in Edge. Browser tests use a local, untracked `sample.wav` of 2–30 seconds with a nonzero signal. CI supplies a synthetic PCM buffer. The suite requires no paid API calls.

See the [QA report](docs/qa/10_FINAL_TEST_REPORT.md), [feature inventory](docs/qa/02_FEATURE_VERIFICATION.md) and [demo script](docs/demo-script.md).

## Privacy and limitations

- Use one local server process for one user. Jobs are in memory. The service has no public authentication or tenant isolation.
- Uploads can spool temporarily to disk. Live sends converted audio, settings and hints to Sarvam. The reference stays local. Review provider retention policies before using sensitive clips.
- VoiceBench AI does not archive recordings. Full results remain in server memory for about ten minutes. Refresh or close the tab to clear browser state.
- SQLite stores metrics, settings, names and comparison hashes. Text and annotation retention is opt-in. Use neutral names, delete saved runs in History and store exports under `private/` or `reports/`.
- Synthetic noise cannot represent all real environments. A result for one speaker does not establish population accuracy. Review flagged phrases manually.

## Roadmap

Planned work includes long-file jobs, repeated trials, per-language summaries and speaker-aware uncertainty. See the [roadmap](ROADMAP.md) and [implementation status](IMPLEMENTATION_STATUS.md).

## Third-party acknowledgments

Inter uses the SIL Open Font License. Lucide uses ISC and includes Feather icons under MIT. React and Vite use MIT. [Third-party notices](THIRD_PARTY_NOTICES.md) cover bundled assets, Python dependencies, FFmpeg, libsndfile and the standalone SDK. Third-party terms remain in effect. No private recordings or external datasets are included.

## Author

**Divij Kulkarni**

GitHub: https://github.com/divijkulkarni

## License

This project is licensed under the MIT License.
See the [LICENSE](LICENSE) file for details.

Copyright (c) 2026 Divij Kulkarni
