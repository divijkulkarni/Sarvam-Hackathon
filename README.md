# VoiceBench AI — Find where speech AI breaks.

![Sarvam AI](https://img.shields.io/badge/Sarvam%20AI-F15A29?style=flat-square)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-008578?style=flat-square&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=flat-square&logo=react&logoColor=61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-646CFF?style=flat-square&logo=vite&logoColor=white)
![IndicXlit](https://img.shields.io/badge/IndicXlit-6D4CBD?style=flat-square)
![ONNX Runtime](https://img.shields.io/badge/ONNX%20Runtime-334155?style=flat-square&logo=onnx&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-075985?style=flat-square&logo=sqlite&logoColor=white)
![RapidFuzz](https://img.shields.io/badge/RapidFuzz-007C83?style=flat-square)
![Docker](https://img.shields.io/badge/Docker-186BC4?style=flat-square&logo=docker&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-0A6FA4?style=flat-square&logo=pytest&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-257B42?style=flat-square)
![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-1662C4?style=flat-square&logo=githubactions&logoColor=white)
![MIT License](https://img.shields.io/badge/MIT%20License-475569?style=flat-square)

**Sarvam Year-End Hackathon · Open Initiative**

Built by **Divij Kulkarni** · [Install](#installation) · [Results](#evidence) · [Methodology](#evaluation-methodology) · [MIT license](LICENSE)

**Demo video** · Link pending. Try **Explore Demo** locally without a key or recording.

## The problem

In a Hindi-English request, *cancel mat karna* means “do not cancel.” Drop *mat* and the instruction reverses. A single word error can matter more than several spelling changes. Meanwhile, writing the same phrase in Roman and Devanagari scripts can produce a high word error rate.

VoiceBench AI lets you compare **Sarvam Saaras v4** transcripts with a checked reference, trace edits back to individual words and see how the same recording changes under controlled noise. It focuses on Hindi and Marathi, including Romanized text and English code-mixing. Separate review flags draw attention to possible changes in quantities, negation and critical phrases.

![VoiceBench AI home screen with Run a Benchmark and Explore Demo](docs/screenshots/workspace.png)

## Try it in one minute

1. [Start the app](#installation) and choose **Explore Demo**. Leave the audio condition on **Clean**.
2. Select **5 dB**. Compare the budget, the missing departure city and the missing *mat*. The sample still matches 18 of 22 reference words.
3. Switch **Evaluation metric** to strict, inspect the edits and export JSON, CSV, Markdown or a printable report.

![Illustrative 5 dB result with four review flags and the reference beside the generated transcript](docs/screenshots/stress.png)

Both screenshots show the built-in Sample workflow. It uses fixed text. Selecting a personal recording in Sample does not produce a transcription of that recording.

## Benchmark workflow

| Workspace | What to do |
| --- | --- |
| Evaluate Speech | Record or upload a short clip. Check silence and clipping. Supply a reference in the intended output script. |
| Stress Lab | Apply seeded white or pink noise, change speed or simulate telephone bandwidth. Compare each condition with clean audio. |
| Results | Inspect aligned edits, response time, match rates, critical discrepancies and WER/CER. Check warnings against the original audio. |
| History | Compare saved runs and change one setting at a time. Historical scores retain their original rules. |

For Live, choose Hindi (`hi-IN`), Marathi (`mr-IN`) or automatic detection. Try **Transcribe** for native writing, **Translit** for Romanized output or **Codemix** for mixed writing. **Translate** produces English for human review. Verbatim is available in advanced settings. The app accepts clips of 0.1–30 seconds up to 12 MB. PCM WAV is a useful fallback if a codec fails.

## Installation

From the project root on Windows, use Python 3.14 with the `py` launcher, Node.js with npm (CI uses Node 24), and PowerShell. Setup needs internet access for dependencies. The built-in demo needs no external service.

```powershell
.\setup.ps1
.\start.ps1
```

Setup installs the pinned backend dependencies in `.venv`, runs `npm ci` and builds the frontend. Open [VoiceBench AI](http://127.0.0.1:8765) or the [interactive API](http://127.0.0.1:8765/docs). Use `.\start.ps1 -Port 8766` if needed. Stop with Ctrl+C.

If local script execution is restricted, run the following commands directly from the project root.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8765
```

### Optional Live configuration

Stop the server. Create a local copy without overwriting an existing configuration.

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

Edit only your local `.env`. Replace the placeholders for providers you intend to use. Leave unused keys empty. Restart with `.\start.ps1`.

```dotenv
SARVAM_API_KEY=<your-sarvam-key>
RATE_INR=0.49
TIMEOUT=45
# MAX_REQUESTS=10
# MAX_INR=3
```

- Live recognition and optional Sarvam Transliteration use the Sarvam key. **Local evaluation is the default**.
- A configured installation can open in Live mode. Check the mode and cost estimate before approval. Each condition can incur charges. The rate is a configurable INR/minute estimate. Timeout is in seconds. Set per-run limits explicitly if needed. The provider account determines actual charges.
- Use a single loopback server. Read the [access policy](docs/api.md#usage-policy) before using Docker or changing `VOICE_DEPLOYMENT`.

## Architecture

```mermaid
flowchart TD
  UI["React + TypeScript"] --> API["FastAPI on loopback"]
  API -->|Sample| Demo["Fixed examples"]
  API -->|Live| Audio["Decode and transform audio"]
  Audio -->|Approved audio| STT["Sarvam Saaras v4"]
  STT --> Eval["Local alignment and scoring"]
  Demo --> Eval
  Eval --> Results["Results and exports"]
  Eval --> History[("SQLite history")]
  API -->|Optional text review| Assist["Sarvam Transliteration"]
  Assist -->|Review suggestions| Results
```

The [speech client](backend/provider.py) sends mono 16 kHz WAV to Saaras v4 or v3. The v4 client supports keyterm hints. The separate [Sarvam Transliteration client](backend/sarvam_transliteration.py) provides text projections for assisted cross-script review. Provider agreement cannot establish equivalent meaning.

**Stack** · React 19, TypeScript and Vite for the interface. Python 3.14, FastAPI, Uvicorn and HTTPX for the API. SoundFile, FFmpeg and NumPy for audio. RapidFuzz and Unicode processing for alignment. SQLite for history. Pytest and Playwright for regression checks.

## Evaluation methodology

| Measure | Interpretation |
| --- | --- |
| WER | Word substitutions + deletions + insertions, divided by reference words. Multiply by 100 for percent. Insertions can push it above 100%. |
| CER | The same edit calculation on Unicode code points, including spaces, divided by reference code points. |
| Word and character match rates | Equal aligned reference items divided by the corresponding reference length. Extra output items increase error rates without directly reducing reference coverage. |
| Real-time factor | Provider latency divided by submitted audio duration. |

**Strict** preserves original case, spelling and code points. **Normalized** starts from NFC, case folding and whitespace handling with configurable digit, punctuation and filler rules. Compare both against the same checked reference. Translation and missing references are unscored.

**Experimental review** separates script differences from literal scoring. Enhanced projections and grouped WER have different units and assumptions. Grouping can treat a recognized quantity as one unit. Protected warnings or numerical uncertainty can withhold that estimate. Transliteration proposals never grant strict recognition credit. Names, homophones, dates and code switches still need human review.

**Stress testing** compares the clean clip with descending signal-to-noise ratios. The first scored condition above the selected WER limit (default 25%) marks an observed failure for that run. Missing conditions and one-off trials limit interpretation. See the [measurement protocol](docs/methodology.md), [assisted review limits](docs/hybrid-evaluation.md) and [speech benchmark protocol](VOICEBENCH_FINAL_BENCHMARK_PROTOCOL.md).

## Engineering journey

A familiar ticket request reached zero enhanced WER. A new flight request then exposed a vocabulary shortcut. That failure led to open-vocabulary transliteration, separate literal scores and a review path that can leave uncertain words unresolved.

A baseline of **149,207 text pairs** tested the evaluator. In a separate five-policy comparison, corrected local review made 411 decisions on 946 eligible pairs and got 402 right against the available labels. It withheld 535. That trade-off explains why cloud suggestions remain optional.

[Development timeline](docs/DEVELOPMENT_JOURNEY.md) · [Issue history](docs/ISSUE_HISTORY.md) · [Engineering decisions and Sarvam feedback](docs/ENGINEERING_DECISIONS.md) · [Benchmark results](docs/BENCHMARK_RESULTS.md) · [Known limitations](docs/KNOWN_LIMITATIONS.md)

## Evidence

### Automated checks at UI freeze

The figures below describe the full internal freeze. This public source edition omits two working reports and three test modules containing transcript examples without verified redistribution permission. Runtime code is unchanged. The included checks cover a smaller suite. See [release scope](docs/KNOWN_LIMITATIONS.md#public-source-edition).

| Suite | Passed |
| --- | ---: |
| Backend with optional local model | 754 |
| Separate IndicXlit integration suite | 35 |
| Playwright in Microsoft Edge | 38 |
| **Total** | **827** |

The base backend run recorded 666 passes and 88 skips. It overlaps the model-enabled suite and is excluded from the total. These checks cover implementation behavior. Speech accuracy requires separate evidence.

### Four saved Live smoke runs

Existing Saaras v4 reports record four completed runs. These are individual observations against user-supplied references. The screenshots above use illustrative data.

| Run | Conditions | Strict WER | Normalized WER |
| --- | --- | ---: | ---: |
| Hindi transcription | Clean | 18.18% | 18.18% |
| Marathi code-mixed output | Clean | 16.67% | 0.00% |
| Marathi audio, translation | Clean, no reference | Unscored | Unscored |
| Hindi transcription with pink noise | Clean and 30, 20, 15, 10, 5, 0 dB | 18.18% throughout | 18.18% throughout |

The Marathi example shows why the scoring policy matters. The Hindi sweep never crossed 25% WER on that clip. It establishes no general noise threshold. There is no independent validation of semantic equivalence or population-level recognition accuracy.

### Reproduce software checks

Run `.\test.ps1` after setup. It runs pytest, Ruff, Prettier, TypeScript, the production build and Playwright workflows in Edge. Browser tests generate a two-second synthetic WAV in memory on both local and CI runs. No local recordings are required. The suite requires no paid API calls.

<details>
<summary>Optional local IndicXlit installation</summary>

Run after setup, with the server stopped. The model setup command downloads pinned artifacts and verifies their checksums.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install --only-binary=:all: -r backend/requirements-xlit.txt
& $py -m pip check
& $py -m backend.xlit
```

Restart the app after installation. The model cache defaults to the user's `.voicebench` directory. See [validation notes](docs/xlit-gate.md).

</details>

## Privacy and known limitations

- Use authorized recordings and neutral run names. Uploads may spool temporarily to disk. Live sends converted audio to Sarvam. Each enabled external text reviewer receives both original texts. Review provider terms before sending sensitive material.
- The app does not archive recordings. Full results can remain in server memory for about ten minutes. SQLite stores metrics, settings, names and comparison hashes. Text and annotation retention is opt-in.
- **Exports may contain original text even with history retention off.** Keep exports, recordings, databases and keys private. Delete saved runs in History when finished.
- Review flags have partial language coverage. Zero flags cannot guarantee preserved intent. Listen to the recording before relying on critical instructions.

## Attribution and license

- Sarvam AI provides Saaras and Sarvam Transliteration.
- Local candidates use AI4Bharat IndicXlit via the community INT8 ONNX export by wasi-master. Original checkpoint parity is unverified. See [third-party notices](THIRD_PARTY_NOTICES.md).
- VCRD 1.0 is Divij Kulkarni’s synthetic text-pair dataset. External diagnostic work references [Dakshina v1.0](https://github.com/google-research-datasets/dakshina) by Roark et al. (CC BY-SA 4.0) and [COMI-LINGUA](docs/xlit-gate.md) by LingoIITGN (CC BY 4.0). The large corpora and model weights are separate from the included small test fixtures.
- VoiceBench AI © 2026 Divij Kulkarni · [MIT](LICENSE).
