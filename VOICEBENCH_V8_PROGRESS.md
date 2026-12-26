# VoiceBench V8 progress

Phase A. Working on test/multilingual-v8 at 71b9ac5. Clean initial status. Its only difference from 8be1226 is the V7 progress file. Preserved test/multilingual-v7 and test/multilingual-v6 at 8be1226 and 49e8fdd. Reviewed V7 progress, scoring, model routing, provider and dataset integration. VoiceBenchXlit uses Python 3.14.7. Baseline checks launched. Next: verify provider contract and freeze fixture runner before changing scoring.

## B — Offline baseline
backend/validation.py ran docs/v8-fixtures.json against V7 before edits. 52 rows in docs/v8-baseline.json. Freeze scoring before reading held-out outcomes. Next run the same command with docs/v8-results.json.

## C — Policy freeze
Baseline confirmed 384 + 20 real model + 20 browser, lint and build passed. Provider REST and SDK inspected. Implemented contextual ID handling, scoped negators, model-supported final vowel rule, structured checks and review cues in context, routing, crossscript, multilingual and main. Updated policy assertions. 384 backend + 20 model passed in first iteration, then 19 focused tests passed. No model edits planned after held-out inspection. Next run validation and live dry run.

## D — Frozen comparison
Ran backend.validation on docs/v8-fixtures.json to docs/v8-results.json. Held-out acceptance 9→12/13, 0 false accepts, 13/16 negatives rejected and 3 abstentions. Expected flag coverage 5→8/8. Development failures still include cholesterol, Monday and reverse. Do not tune on held-out data. Next implement synthetic workflow.

## E — Controlled synthetic speech
backend/synthetic.py, docs/v8-{smoke,speech,dry,plan,live}.json. Dry plans 2 and 10 calls. Hindi smoke only used --live --max-inr 0.5. Two HTTP 200 responses, 1.84 s synthetic speech, estimated ₹0.05103, zero word edits. No retained content or retries. Do not rerun live. Next add Dataset controls and mocked safety tests.

## F — Datasets
Added local text, plan and local-only paid speech routes, Validation.tsx in Datasets, report denominators, backend safety tests and browser export test. Existing report and history use policy metadata. Next run full suites and audits.

## G — First regression pass
407 backend, 20 real model passed. Ruff, pip check, frontend lint and production build passed. Browser 19/21 passed. New JSON picker collided with two existing audio manifest tests. Added application/json to validation picker. Rerun full browser suite without changing those assertions.

## G — Rerun
21/21 Playwright passed including export. Prettier and tsc/Vite/postbuild passed. pip-audit and npm audit found no known vulnerabilities. Bandit reported low findings only. 448 passing tests across three suites. Next finalize reports, run redacted scan and verify refs.

## H — Local handoff
Completed VOICEBENCH_V8_IMPLEMENTATION_REPORT.md and VOICEBENCH_V8_VALIDATION.md, README and docs/methodology. Redacted scan passed, diff check clean. No staging or commits. Branch test/multilingual-v8 at 71b9ac5. Resume in the repository with the PowerShell block in the implementation report. Use fresh offline output paths. Do not repeat the live smoke. Remaining work before validated use needs independent bilingual data, particularly ambiguous loanwords and code switches. No further tuning on these held-out examples.

## I — Account handover and V8.1 offline review

**Decision** — ready for local experimental review. The original human reference question is open. No evidence supports a revised live WER or automatic semantic equivalence.

### Recovery and attribution

The active chat folder held older reports. Work continued in the original Downloads repository. Read-only branch, status, log, branch -avv, both diff stats and remote inspection found test/multilingual-v8 at 71b9ac5, origin divijkulkarni/Sarvam-Hackathon, 11 modified tracked files, 16 untracked and nothing staged. No remote contact. V7 progress is tracked. Existing V8 code, reports and fixtures were already local changes. Sections A–H above describe the earlier session.

Git records d1e9d78 initial STT, 235d371 platform, d4ce4d4 dataset safeguards, 6b5e6a2 versioned scoring, 8d9d74c optional local limits, 32a47f1 and 997f086 currency fixes, 8af78cb separation of Unicode and IndicXlit on fix/final-multilingual-evaluation-hardening, 49e8fdd V6, 8be1226 V7 and 71b9ac5 V7 documentation. Exact V2–V5 boundaries are undocumented. The separate final correction report describes multilingual-4. No timestamps or refs changed. No eligibility or submission decision.

FastAPI serves a React/TypeScript build and SQLite history. The main provider uses httpx multipart STT with saaras:v4 default and v3 selectable. The standalone initial script uses the SDK. RapidFuzz computes lexical edits. Independent Unicode canonicalization, language routing, optional local IndicXlit and review heuristics feed separate profiles. The existing dataset runner supports offline text evaluation. The recorded two-request Hindi synthetic smoke is historical. It does not resolve manual Hinglish validation.

### Evidence from local history

A read-only SQLite check found four single-row V7 entries. The two 1/13 entries shared a digest. Counting that input once yields (2 + 5 + 1) / (14 + 14 + 13) = 19.51%. This reconstruction includes six unresolved substitutions and two deletions. It cannot identify which edits are correct. The manual figure corresponds to 3/41 but lacks a recoverable adjudication trail. History had no row transcripts. No verified linked original recordings were found. The five owner-reported pairs in docs/v8-fixtures.json cover nahi/नहीं, padega/पड़ेगा, cholesterol/कोलेस्ट्रॉल, Monday/मंडे and reverse/रिवर्स. The first two receive experimental credit and the other three remain unresolved. Individual pairs do not reconstruct full utterances.

### Changes in this session

- backend/metrics.py, multilingual.py and context.py preserve numeric punctuation, detect signed fractions and flag ordered negator class changes. Previously punctuation stripping could turn .5 mg into 5 mg, and counting negators alone missed nahi versus mat. Shorthand fractions now abstain from enhanced and experimental scores. Case-sensitive quantity disagreements such as 5 mg versus 5 Mg block an otherwise identical enhanced score. Strict scoring remains unchanged.
- backend/routing.py and crossscript.py distinguish multilingual-8.1 and v8-context-2 from earlier results. backend/test_contract.py and frontend/audit.spec.ts verify the new identifiers.
- backend/validation.py adds strict and normalized CER. Missing target edit counts previously lowered exact preservation. Only specified targets contribute now. frontend/src/Validation.tsx displays separate rates and unresolved counts. frontend/workflow.spec.ts checks the empty prediction display and export.
- backend/test_v8.py adds 15 synthetic regression cases for decimal and sign loss, currency, percent, unit case, negator classes, lexical rates and optional targets. README.md, docs/api.md, docs/methodology.md and this report document usage and limits. No dependencies, frozen targets, database migrations or models changed.

### Reproduction on this installation

PowerShell startup failed in the automation shell while loading netstandard. Verification used cmd.exe from the repository root. Run these commands in a fresh Command Prompt with the existing Python 3.14.7 VoiceBenchXlit environment, pinned ONNX files, project .venv, frontend dependencies, Edge and local sample.wav. Use fresh output names on subsequent runs.

~~~bat
rem Run from the repository root
set PYTHONUTF8=1&& set PYTHON_DOTENV_DISABLED=1&& set SARVAM_API_KEY=
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m pytest -q
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m pytest backend/integration_xlit.py -q
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m pip check
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m ruff check backend
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m ruff format --check backend
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m backend.validation docs/v8-fixtures.json %TEMP%\voicebench8-1798137308338-final.json
call npm.cmd --prefix frontend run lint
call npm.cmd --prefix frontend run build
call npm.cmd --prefix frontend test -- --output=%TEMP%\voicebench8-1798137308338-browser
~~~

| Offline check | Incoming V8 | Final V8.1 | Failed / skipped in each |
|---|---:|---:|---:|
| Pytest including contracts, multilingual, numeric, API and mocked failures | 407 | 422 | 0 / 0 |
| Explicit IndicXlit integration | 20 | 20 | 0 / 0 |
| Playwright Edge | 21 | 21 | 0 / 0 |
| pip check, Ruff lint and format, Prettier, tsc/Vite/postbuild | passed | passed | checks without test counts |

Baseline and intermediate browser commands used --output=test-results-review1 and --output=test-results-review2 respectively. A focused run with %LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m pytest backend/test_v8.py backend/test_multilingual.py -q passed 190 with zero failures or skips. Initial frontend lint flagged Validation.tsx formatting, resolved with call frontend\node_modules\.bin\prettier.cmd --write frontend/src/Validation.tsx. Intermediate full run passed 419 backend, 20 integration and 21 browser before three more numeric tests. Its replay used the suffix -replay.json instead of -final.json. No independent npm typecheck script. Starlette deprecated httpx TestClient usage, Vite warned about lucide-react use-client directives and Playwright reported NO_COLOR overridden. No missing model artifacts.

### Frozen replay

Compared all 52 rows to archived docs/v8-results.json. Excluding timing and new fields, only v8-13 normalized WER changed. ID AB-013 versus ID AB-031 now counts one edit in two tokens (50%) instead of three tokens (33.33%) because the numeric hyphen stays attached. Strict WER and experimental estimates were stable. Development had 5/9 equivalent acceptances, 11/12 negative rejections and one abstention. Held-out had 12/13 equivalent acceptances, 13/16 negative rejections, three abstentions, zero observed false accepts and 8/8 expected flag sets. This previously inspected synthetic split is regression evidence only. See VOICEBENCH_V8_VALIDATION.md for the original V7 comparison. Unresolved loanwords, limited language-specific rules, whitespace tokenization and case folding still require human review.

### Local startup and next validation

In a fresh Command Prompt with the built frontend, run

~~~bat
rem Run from the repository root
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8765
~~~

Open http://127.0.0.1:8765 and use offline rehearsal or Datasets text validation. The default local server may read .env. This session made zero Sarvam calls and incurred ₹0. Git ignores .env, which is untracked by Git. The production JS scan found neither the key variable name nor the subscription header. No credentials printed, recordings transmitted, commits, staging, synchronization, deployment or submission.

After independent bilingual annotation, request explicit permission for three STT-only saaras:v4 transcribe requests on consented clips up to ten seconds each covering a Hinglish prohibition, decimal INR payment and mixed-script loanword. Prefer verified original recordings if recovered. At the historical ₹0.49/min assumption, 30 seconds estimates ₹0.245 before rounding. Verify current billing before approval. Stop on missing consent, unclear references, changed rates, estimated spend above ₹0.25, first error, timeout or unexpected disclosure. No retries. Compare frozen manual labels and strict, normalized and experimental alignments separately. Record disagreements without retuning the existing split.

Final local state expected on test/multilingual-v8 at 71b9ac5 with 13 tracked modifications, the original 16 untracked paths and two generated Playwright .last-run.json files in frontend/test-results-review1 and review2. Leave these generated files out of any future commit. No staging.
