# VoiceBench AI V9 engineering handover

**Scope** — local tools for testing evaluator reliability. Human adjudication, production accuracy and competition eligibility remain open. [Verification evidence](VOICEBENCH_V9_VALIDATION.md) · [initial inventory and commands](VOICEBENCH_V9_PROGRESS.md) · [annotation guide](docs/v9-annotations.md).

## Recovery and changes

Reviewed the local branch, history, branches, status, both diff stats and origin URL. The V8.1 work existed as local modifications on test/multilingual-v8 at 71b9ac5. Preserved the 13 tracked modifications, 18 untracked files including two historical test outputs, existing reports and the original 52 cases. The Git log identifies V6 at 49e8fdd, V7 at 8be1226 and the Unicode correction at 8af78cb. No stage, commit, branch change, remote synchronization, publication, deployment or submission. Keep temporary runs, generated builds, databases, private manifests and recordings out of commits. Git history alone cannot date the uncommitted V8 and V9 work.

| V9 files | Engineering change |
|---|---|
| backend/study.py, backend/validation.py, backend/main.py | Separate schema 2 with strict typed metadata, label-blind evaluation, overlap screening, deterministic digest, per-partition quality groups, CLI comparison, local API and scoring lock. The original schema 1 remains usable. Studio reuses one normalized alignment for spans and scoring. |
| backend/context.py, backend/multilingual.py, backend/routing.py, backend/crossscript.py | Additional SI unit and alphabetic ID checks. A protected conflict can now suppress an experimental zero. The scoring change warrants multilingual-9 / v9-context-1. |
| backend/pilot.py, backend/provider.py | Dry preflight and exact three-clip plan. Existing Studio connection retry stays unchanged. The pilot opts out. |
| backend/profile_study.py, backend/test_study.py, backend/test_contract.py | CPU and memory probes, deterministic randomized invariants, schema, metadata, redaction, numeric and polarity controls, API checks, mocked pilot failure, updated version and deterministic in-flight deduplication test. |
| frontend/src/Study.tsx, Dataset.tsx, main.tsx | Integrated local study view, import, private annotation round trip, per-case offsets, grouped denominators and JSON results. Ten-minute study timeout. Other requests retain their prior timeout. |
| frontend/audit.spec.ts, frontend/workflow.spec.ts | CSV version, malformed input, 390 px layout, annotation round trip, grouping, export and nonpersonal guard. |
| Dockerfile | Include both public project-authored fixture files required for overlap checks. No Docker build or deployment tested. |
| README.md, docs/api.md, docs/methodology.md, docs/v9-annotations.md, docs/v9-development.json, docs/v9-template.json, docs/v9-pilot.json and three VOICEBENCH_V9 reports | Usage, contracts, synthetic examples, pending forms, safeguards and evidence. |

The existing FastAPI, SQLite, React, RapidFuzz and IndicXlit stack, lexical profiles, history, local audio processing, synthetic safety controls and existing report formats remain in place. No new dependencies, database changes or remote model. Study reports use JSON. The existing Studio JSON, CSV, Markdown and print/PDF paths remain separate. Existing historical scores stay as recorded.

## Defects and limits

The previous unit check depended on full canonical sentence equality. A script difference elsewhere prevented that check even when a unit collapsed under case folding. On the development pair nahi 5 mg versus नहीं 5 Mg the previous diagnostic returned zero with a quantity flag. V9 withholds the estimate and keeps the warning and review spans. V8.1 also missed mW/MW and case-only changes to alphabetic IDs after explicit markers. Strict comparison preserves those distinctions. Unicode case folding remains lossy by design. A review cue is conservative and can also arise from formatting.

Reviewed short words, inflections, combining marks, script punctuation, mixed digits, identifier routing and language hints. The development loanwords cholesterol / कोलेस्ट्रॉल, Monday / मंडे and reverse / रिवर्स each retain an unresolved substitution. The current reading and model agreement tests do not justify automatic credit. A single word can represent a loan, a name or a different spoken form. No special mappings. Whitespace token boundaries, partial negation classes, local scope, incomplete units and optional artifacts limit coverage. Code switching is declared and reviewable. No sentence-level semantics or representative speaker distribution was demonstrated.

## Start locally

Use a fresh Command Prompt with the existing .venv, frontend node_modules and model-enabled interpreter. README covers initial dependency and model setup.

~~~bat
rem Run from the repository root
set PYTHON_DOTENV_DISABLED=1
set SARVAM_API_KEY=
call npm.cmd --prefix frontend run build
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8765
~~~

Open http://127.0.0.1:8765 and choose Datasets → Evaluator validation and annotations. Use docs/v9-development.json. Export the study, then compare a repeat with backend.study --compare as in the progress log. Comparison requires the same dataset digest, version, metric definition, schema, model revision, runtime and availability, and no model failures. It lists changed case IDs without claiming improvement. Compare trusted, complete local exports only. The CLI does not authenticate reports.

## Controlled real-speech pilot — blocked and unexecuted

Only one project WAV was located. There is no verified association with the original runs, consent or checked three-clip set. No human validation or repeat synthetic request was attempted. The public [Sarvam pricing page](https://www.sarvam.ai/api-pricing) lists ₹0.49/min for pay-as-you-go STT. At 30 seconds that is ₹0.245 before rounding. Account-specific billing, minimums and rounding remain unverified. Stop if they are uncertain, changed or would exceed ₹0.25. This ceiling bounds the estimate only.

1. In a private folder outside Git, copy docs/v9-pilot.json. Obtain specific consent to share audio with Sarvam and independently reviewed references for a Hinglish prohibition, decimal INR payment and mixed-script loanword. Use distinct mono PCM16 16 kHz WAVs named after each id, each at most ten seconds. Fill SHA-256 values, pseudonymous reviewer tokens and references. Confirm the plan fields only with evidence. Never use the repository sample by default.
2. From the project root set PILOT to that private folder. The first command below is an example hash check, followed by a dry plan. Dry mode needs no API key. The shipped template intentionally fails preflight.
~~~bat
certutil -hashfile "%PILOT%\prohibition.wav" SHA256
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m backend.pilot "%PILOT%\plan.json"
~~~
3. Obtain explicit approval for that exact printed fingerprint, three clips and the estimated charge. After approval only, in a fresh shell with server-side credentials, set APPROVED_DIGEST to the approved fingerprint. This command incurs charges.
~~~bat
%LOCALAPPDATA%\VoiceBenchXlit\Scripts\python.exe -m backend.pilot "%PILOT%\plan.json" --confirm-paid %APPROVED_DIGEST% --output "%PILOT%\private-results.jsonl"
~~~
4. Each request uses saaras:v4, transcribe, hi-IN and rewrapped PCM audio without file metadata. No references or keyterms sent. No TTS, retries or automatic resume. The first error or timeout stops the batch. Interrupt immediately on unexpected disclosure. Inspect account usage before considering another attempt. The exclusive output contains one private JSON line per success with fingerprint, id, language and hypothesis. Merge locally by id into pending real-speech records for blind review. Check action scope, decimal value, currency and loanword uncertainty against the frozen references. No predetermined target WER.

## Next milestone

Obtain an independently sampled, consented, speaker-disjoint evaluation set. Freeze the study protocol before viewing scores, preserve separate reviewer judgments and adjudicate disagreements. Report uncertainty using the sampling design and examine errors by language and critical category. The three-clip pilot alone cannot meet the [existing release gate](docs/xlit-gate.md).
