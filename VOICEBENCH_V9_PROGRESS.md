# V9 engineering log

## Recovery

Original Downloads working copy on test/multilingual-v8 at 71b9ac5. V6 49e8fdd, V7 8be1226 and correction branch 8af78cb intact. Nothing staged. Preserve the following incoming changes including old browser outputs.

~~~text
 M README.md
 M backend/crossscript.py
 M backend/main.py
 M backend/metrics.py
 M backend/multilingual.py
 M backend/routing.py
 M backend/test_contract.py
 M docs/api.md
 M docs/methodology.md
 M frontend/audit.spec.ts
 M frontend/src/Dataset.tsx
 M frontend/src/Report.tsx
 M frontend/workflow.spec.ts
?? VOICEBENCH_V8_IMPLEMENTATION_REPORT.md
?? VOICEBENCH_V8_PROGRESS.md
?? VOICEBENCH_V8_VALIDATION.md
?? backend/context.py
?? backend/synthetic.py
?? backend/test_v8.py
?? backend/validation.py
?? docs/v8-baseline.json
?? docs/v8-dry.json
?? docs/v8-fixtures.json
?? docs/v8-live.json
?? docs/v8-plan.json
?? docs/v8-results.json
?? docs/v8-smoke.json
?? docs/v8-speech.json
?? frontend/src/Validation.tsx
?? frontend/test-results-review1/.last-run.json
?? frontend/test-results-review2/.last-run.json
~~~

Recovered multilingual-8.1 / v8-context-2, schema 1 validation, optional ONNX, separate lexical and experimental scores, and opt-in synthetic speech. No verified independent human labels. Offline baseline launched. Probes reproduced an experimental zero for a mixed-script mg/Mg conflict and a missed mW/MW contrast.

## Baseline

422 Pytest, 20 explicit model and 21 Edge passed, zero skips or failures. Ruff lint/format, pip check, Prettier and TypeScript/Vite succeeded. Replayed 52 rows to %TEMP%\vb9-1798138073625-base.json. Next add a separate local schema 2, including partition checks against frozen cases. Preserve original labels and costs.

## Implementation

Added schema 2, local study runner, text-only endpoint, selective metrics and tests. Multilingual-9 / v9-context-1 withholds an experimental zero on protected conflicts and expands SI unit detection. No loanword aliases. Initial focused run passed 88. Profiling showed repeated normalization and scoring cost 0.1402 ms vs 0.0647 ms for reuse on the short probe. Reused one lexical result in main.execute. The previous frozen files are untouched.

## Browser, privacy and pilot

45 initial study tests and a focused 390 px Edge import/export test passed. Audited SQLite metadata and recording counts only. No three verified clips or linked V7 transcripts. Prepared dry-by-default pilot and disabled connection retries on that explicit path only. Public package advisories returned no known findings. No recordings sent.

## Release candidate

Baseline-to-V9 replay matched on all 52 rows except timing. First full verification passed 471 backend, 20 integration, 22 browser. A privacy review prompted a loopback and server-capability gate before browser file selection, rejection of redirected study requests and a pre-parse server check. Repeat suites with this final guard.

## Verification commands and reruns

All commands below use cmd.exe from the project root. Offline environment assignments were scoped to test processes. The paths shown are the actual outputs. Choose new paths for any rerun, including browser output because Playwright initializes that directory.

~~~bat
rem Run from the repository root
set PYTHONUTF8=1&& set PYTHON_DOTENV_DISABLED=1&& set SARVAM_API_KEY=
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m pytest -q
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m pytest backend/integration_xlit.py -q
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m pip check
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m ruff check backend
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m ruff format --check backend
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m backend.validation docs/v8-fixtures.json %TEMP%\vb9-1798138073625-verified.json
call npm.cmd --prefix frontend run lint
call npm.cmd --prefix frontend run build
call npm.cmd --prefix frontend test -- --output=%TEMP%\vb9-1798138073625-guard
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m backend.study docs/v9-development.json %TEMP%\vb9-1798138073625-dev.json
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m backend.study docs/v9-development.json %TEMP%\vb9-1798138073625-repeat.json --compare %TEMP%\vb9-1798138073625-dev.json
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m backend.profile_study
.venv\Scripts\python.exe -X utf8 -m bandit -q -r backend -ll
git diff --check
~~~

The baseline used the same commands for pytest, integration, pip check, Ruff, frontend lint/build/test and schema 1 replay with suffix -base for browser output and -base.json for replay. The first candidate used -final and -final.json. The privacy pass used -guard and -guard.json. Final test synchronization only affected backend/test_contract.py. Additional targeted invocations used the same interpreter and offline variables.

~~~bat
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m pytest backend/test_v8.py backend/test_crossscript.py backend/integration_xlit.py -q
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m pytest backend/test_study.py -q --tb=short
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m pytest backend/test_study.py backend/test_contract.py -q --tb=short
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m pytest backend/test_api.py backend/test_audio.py backend/test_contract.py -x -q --tb=short
call npm.cmd --prefix frontend test -- --output=%TEMP%\vb9-1798138073625-focused -g study
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m backend.study docs/v9-development.json %TEMP%\vb9-1798138073625-first.json
~~~

Focused runs passed 88, then 45/46/49 as study coverage grew, 94, 51 and one browser workflow respectively. Zero skips. These overlap the full runs. Initial import-order lint, a profiling lambda and a JSX delimiter caught by Prettier were corrected. The privacy pass had 470 backend passes and one failure in test_jobs under concurrent load. Its mock slept 0.4 seconds per call and the first job could finish before the second upload decoded. The unchanged deduplication assertion passed on immediate focused replay. Replaced the fixed sleep with a bounded event released after duplicate submission. Privacy pass model tests 20/20 and Edge 23/23.

### External advisory checks

~~~bat
.venv\Scripts\python.exe -X utf8 -m pip_audit --disable-pip --no-deps -r backend/requirements-xlit.txt --timeout 10
call npm.cmd --prefix %TEMP%\vb9-1798138073625-public audit --registry=https://registry.npmjs.org --fetch-retries=0
~~~

The temporary npm audit input retained the public registry package graph, with root name and version replaced, and omitted source and project metadata. Only public packages were present. Python queried pinned package advisories without dependency resolution. Both reported no known vulnerabilities. pip-audit recommended hashes. No packages were upgraded. See the validation report for final counts.

## Local handoff

Final event-synchronized run passed 471 backend and 20 integration tests. Edge passed 23 including the privacy test. Zero failures or skips. Ruff checked 32 formatted backend files. pip check, lint, build and Bandit at medium or higher passed. The verified replay and archived V8.1 output agreed apart from timing and policy metadata. Existing branch unchanged. No staging or remote changes. Retain independent and adjudicated partitions as empty until authorized data exists. See VOICEBENCH_V9_VALIDATION.md for measurements and VOICEBENCH_V9_IMPLEMENTATION_REPORT.md for the pilot gate.

Final Git check on test/multilingual-v8 at 71b9ac5 found 16 modified tracked files and 30 untracked files including all incoming work. No staged changes. git diff --check passed. Git ignores .env. A local value-only check against 95 files in frontend sources and builds, backend Python, reports, documentation, logs and temporary validation outputs found zero matches for the configured credential. No subscription header reference in built JavaScript. The check printed counts only.
