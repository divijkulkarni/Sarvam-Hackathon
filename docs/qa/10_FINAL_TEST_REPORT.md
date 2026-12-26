# Personal usage policy regression · section 37

On the corrective branch after 1841ada, all 206 backend and 18 Edge tests passed. No skips or flaky browser cases. Nine additional checks cover repeated full jobs, protected deployment behavior, optional caps, private Compose classification, provider errors and UI confirmation. Python compilation, pip check, npm dependency validation, Ruff, Prettier, TypeScript and production build passed. An isolated loopback Uvicorn smoke check returned null cap, null budget and valid settings.

Three fully mocked Live submissions on identical audio produced three distinct completed jobs and 45 simulated calls. Each job included Clean and all 14 transformations and exceeded the old ₹3 limit under a deliberately high test rate. Estimates matched submitted durations. Existing duplicate in-flight, cancellation and retest tests passed. Edge verified all condition selections, a dismissed payment confirmation with no submission and an enabled dataset run. Simulated provider 402 and 429 each stopped after one attempt. No Sarvam credits spent.

[Usage policy and retained safeguards](../api.md#usage-policy) cover direct local operation, optional limits, deployment defaults, provider errors and resource protections. Protected behavior was tested locally. No public deployment or live billing check was performed.

# Multilingual release candidate

Baseline on main at d4ce4d4 passed 129 backend and 14 Edge cases. After correction 198 backend and 17 Edge cases passed with no failures or skips. The new multilingual module exercised 106 of 118 branches. Python compilation, pip check, npm dependency verification, Ruff, Prettier, TypeScript, production build and local Uvicorn startup passed. Edge ran against the built app, including narrow layouts, script warning, profile changes, clean-only uncertainty, private replay, comparisons, exports and print media. Existing Starlette and Lucide warnings remain. No paid verification was performed.

## Offline paired examples

Percentages below use independent strict and enhanced alignments. The script warning appeared for the Hinglish pair. The other nine pairs used compatible scripts. Results describe constructed inputs in backend/test_multilingual.py.

| Example | Strict WER | Strict CER | Enhanced WER | Enhanced CER | Finding |
| --- | ---: | ---: | ---: | ---: | --- |
| English | 0 | 0 | 0 | 0 | Same wording |
| Hindi | 50 | 45.71 | 0 | 0 | INR 3500 preserved |
| Marathi | 50 | 48.28 | 0 | 0 | INR 2000 preserved |
| Changed amount | 50 | 45.71 | 20 | 10 | INR 3500 to 5300 |
| Hinglish | 100 | 84.92 | 0 | 0 | Supported mapping, INR 1500 preserved |
| Hindi negation | 20 | 11.54 | 20 | 12 | Review polarity |
| Marathi command | 40 | 15.38 | 40 | 16 | Review polarity |
| Destination | 16.67 | 22.22 | 16.67 | 23.08 | Lexical change, no automatic place classifier |
| Currency | 33.33 | 37.5 | 33.33 | 25 | INR to USD |
| Command scope | 55.56 | 33.33 | 44.44 | 32.56 | Review attachment of negation |

A local microbenchmark measured the extra analysis and enhanced alignment at approximately 1.6, 6.9 and 23.1 ms for reference lengths 126, 630 and 1890 characters using repeated Hinglish input. Best mean of three groups of 20. These measurements exclude network calls.

## Manual release check

From the repository root run `powershell.exe -NoProfile -ExecutionPolicy Bypass -File test.ps1` for offline checks. Restart with `.\\start.ps1` after stopping the previous server. Choose Explore Demo, change evaluation mode and inspect the threshold and PDF preview. Turn off browser headers and footers. Check the printed Indic text on your device.

Only with separate paid approval, use Studio in Live mode for one clean clip per language. Use English, Hindi, Marathi and Hinglish fixtures 1, 2, 3 and 5 above with verified matching recordings. Select the intended language, transcribe, no keyterms, no noise and confirm each estimate. Use a Roman reference for Hinglish. Inspect all three profiles. Each clip is a separate submission. A real provider may transcribe numbers in either format. Use the offline changed amount and negation fixtures to verify errors. For a single optional API connectivity check only, `.\\.venv\\Scripts\\python.exe -m backend.live_check --confirm-paid` submits sample.wav without a reference.

The sections below document earlier runs and their original counts.

# Final regression audit · 2026-12-24

**YELLOW · Offline demo candidate.** The local workflow passes. A fresh paid request and a physical microphone check remain outside this run. Production deployment is unapproved.

## Baseline and repair

Clean Windows checkout at `d236f27` on main. Python 3.14.7, Node 26.7.0, npm 11.13.0, Edge via Playwright. The existing Windows test script passed 129 backend and 13 browser cases before changes.

**DATA-01 · P2 · Fixed.** In Dataset Builder, load two recordings named `same.wav`, give them separate references and import one matching label. The first-match lookup in `frontend/src/Dataset.tsx` replaced both references, silently changing future scores. The regression test failed on the original bundle and the browser snapshot showed both fields overwritten. The importer now rejects duplicate filenames in either input and entries without names. Export requires unique filenames. Running a batch without a manifest still works. The new test verifies preservation on rejection and a successful unambiguous import.

## Final checks

| Area | Outcome |
| --- | --- |
| Metrics, independent oracle and language spans | 59 passed, including edit-distance comparisons on 930 pairs |
| Audio and signal | 34 passed, including six formats and both noise colors |
| API, provider contracts, storage and limits | 36 passed with isolated storage and simulated provider responses |
| Browser audit and end-to-end workflows | 11 audit and 3 workflow tests passed against Uvicorn. Zero flaky, skipped or failed cases |
| Tooling | Compilation, pip check, Ruff, npm dependency tree, strict unused-symbol checks, Prettier and Vite passed |
| Containers | Compose configuration and Docker build passed. A disposable container served the UI, license and offline demo with an empty history and no configured key |
| Privacy and branding | Original sample checksum unchanged. Browser verified author, title, API metadata, notices, exports and Sample attribution. Bundled license and notices matched source |

**143 distinct cases passed.** No separate component runner. Browser testing includes nine viewport widths and a virtual audio device. Branches hit under coverage.py were 42/44 for metrics, 28/28 for audio, 68/80 for main and 17/18 for provider. The Starlette TestClient deprecation and Lucide build warnings remain non-blocking.

## Measurement and rehearsal

- One substitution in two words gave 50% WER. Changing cat to cut gave 33.33% CER. RTF was 0.2 for 2/10 seconds and 2 for 10/5. Independent aggregation examples returned 20% micro and 31.25% macro WER.
- Pink and white noise each measured 30, 20, 15, 10, 5 and 0 dB within 0.1 dB on controlled input. The threshold fixture passed at 15 dB and failed at 10 dB for a 20% limit.
- Explore Demo produced 0%, 0%, 9.09% and 18.18% WER for Clean, 20, 10 and 5 dB. No crossing at the default 25% limit. These fixed examples do not measure Sarvam performance.
- The isolated performance run persisted 41 four-condition jobs. Two server restarts recovered the saved result in 1.115 and 1.065 seconds. The 25-job group took 2.458 seconds. Process working set was about 76.7 MiB at the measurement point.
- Checked the [Sarvam REST contract](https://docs.sarvam.ai/api-reference/speech-to-text/transcribe) for multipart WAV, authentication, duration and v4 keyterms. No live requests or billing checks. Estimates are local assumptions.
- The existing [feature matrix](02_FEATURE_VERIFICATION.md) and [rehearsal guide](11_HACKATHON_READINESS.md) describe scope. No new models, environments or analysis features were added. The local analyst uses deterministic rules. No fresh Windows dependency reinstall, physical device, other browsers or manual PDF typography sign-off.

Local XML, coverage, browser JSON, validation and timing evidence stays under the ignored `docs/qa/evidence/regression/` directory.

## Earlier QA baseline

### Release evidence • YELLOW

Windows test.ps1 passed 129 pytest and 12 Edge tests, 141 unique executable cases. Zero failed or skipped in final suites. Additional JSON reporter pass 12 expected and no flaky cases. Extra runs excluded from totals. JUnit and coverage rerun 10.81 s. Python test file counts 5 api, 1 audio, 30 contract, 1 limits, 11 metrics, 47 oracle, 33 signal, 1 spans. Baseline 19 + 3. No live or hardware checks included. No separate React unit suite.

|Gate|Disposition|Evidence or gap|
|---|---|---|
|A installation|PASS|Clean Windows setup, new venv and npm ci, startup and SQLite, built Docker and persisted on restart|
|B math|PASS|930 deterministic alignment pairs, sentinels, rates and Unicode|
|C audio|PARTIAL|Six codecs, measured synthetic conditions, Edge virtual mic. Physical device pending|
|D Sarvam|PARTIAL|Mocked HTTP and docs. Earlier live results predate repairs. No new paid call|
|E intelligence|PARTIAL|Deterministic limited rules, paired comparisons. No LLM or multi-constraint boundary|
|F product|PARTIAL|Main journeys pass. No standalone arena, advanced retries or full PDF typography review|
|G privacy|PARTIAL|Local key scan and retention tests. No authentication or public approval|
|H presentation|PASS for offline path|Desktop and narrow layouts, demo, stress, history and retest. Live rehearsal pending|

Branch hits in coverage.py with branch measurement enabled. metrics 42/44, audio 28/28, main 68/80, provider 17/18. No excluded modules to inflate totals. Live opt-in and performance scripts are outside the pytest workload. Compilation, Ruff, Prettier, tsc, Vite, pip check, npm ls and Compose passed. Starlette TestClient deprecation and Lucide bundler warnings remain. Remote CI, physical capture, external billing, other browsers and crash recovery unverified. No production approval.

The evidence/ folder is intentionally ignored. Includes baseline and final JUnit XML, coverage JSON, Playwright JSON, screenshots, PDF, CSV, timings and validation JSON. See 09 for source findings, 02 for traceability.
