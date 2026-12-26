# VoiceBench AI local API

**Find where speech AI breaks.** VoiceBench AI uses Sarvam AI for live transcription. [Divij Kulkarni](https://github.com/divijkulkarni/Sarvam-Hackathon) maintains the project under the [MIT License](../LICENSE).

Interactive schema at /docs. GET /api/config returns capabilities and a boolean key check. GET /api/demo returns a text fixture. POST /api/inspect and /api/preview accept audio for local checks. POST /api/runs accepts a settings form field (JSON string). Include a multipart file for Live only. Sample runs compare illustrative text and reject audio attachments with 422. New reports include a simulation boolean. Preview accepts label. Example settings for a free fixture run

```json
{"source":"Sample","reference":"Kal morning","levels":["20 dB","10 dB"],"seed":42}
```

Poll GET /api/runs/{id} until complete, partial, failed or cancelled. GET /api/runs reads up to 100 recent rows and returns valid results. X-History-Skipped reports unreadable entries. Direct reads of corrupt stored reports return 422. Original data is preserved. POST /api/runs/{id}/cancel with an empty JSON object requests cancellation without deleting a completed result. DELETE /api/runs/{id} requests cancellation between conditions or deletes a finished run. Active identical submissions share an ID. Live requires explicit approve=true and a backend key. Calls are sequential per run. Only connection establishment errors trigger a retry. New Live reports separate requests (submitted conditions) and attempts (outbound HTTP attempts). Cost remains a duration estimate per submission. A successful empty transcript sets emptyTranscript, retains full deletion scoring and displays a warning. Check billing before manual retries. A 429 stops further conditions.

The [Sarvam REST reference](https://docs.sarvam.ai/api-reference/speech-to-text/transcribe) recommends saaras:v4. v3 is legacy. Both expose transcribe, verbatim, codemix, translit and translate. Use unknown for detection or select hi-IN or mr-IN. Other provider codes remain outside VoiceBench’s evaluation focus. Authentication uses api-subscription-key. WAV is sent to /speech-to-text. v4 accepts 50 keyterms up to 64 characters each. Word timestamps are available on v4 except translation. Language probability is not transcript confidence. This client requests neither timestamps nor confidence.

The [FAQ](https://docs.sarvam.ai/api/speech-to-text/faq) lists REST 30 s, asynchronous jobs up to 20 files of 2 hours each, and continuous streaming. Pay as you go REST and batch limits are 150 and 20 requests per minute respectively. Check your dashboard and [pricing](https://www.sarvam.ai/api-pricing). This application uses short REST calls only. [Sarvam chat](https://docs.sarvam.ai/api/token-factory/chat-completions) is a possible future analyst. Current analysis is local.

Use docker compose up --build for the optional local container. Compose binds loopback and stores SQLite in a volume. Keep one Uvicorn process because jobs are in memory. Before public use add authentication, user isolation, TLS, accounting, global quotas, durable jobs, hardened decoding and a reviewed retention policy.

The browser supports explicit Live initiation. For a separate paid check, python -m backend.live_check --confirm-paid uses one existing sample.wav. Run only with approval. No paid requests in test.ps1.

## Usage policy

Direct loopback requests in auto mode have no default job spending ceiling, condition quota or 90 POSTs per minute throttle. Both client and server must use loopback addresses. The server decides the policy. API clients receive null for each absent cap or budget from /api/config. An empty or missing MAX_REQUESTS or MAX_INR disables that personal limit independently. Positive values opt into a ceiling. Invalid values disable paid runs. Restart after editing. Evaluate Speech and Stress Lab check enabled limits before confirmation. Dataset Builder checks the whole batch in the UI and submits one server job per clip.

For any shared service, reverse proxy or tunnel set VOICE_DEPLOYMENT=protected, including proxies that strip forwarding headers. Nonlocal, forwarded and unknown connections default to protection. Run creation and all history operations require personal access. Nonpersonal submissions that pass validation return 403 before queueing. Default protected ceilings are 10 requests and ₹3 per job with 90 POSTs per minute per process. Positive environment settings override their corresponding job defaults. These are per-job protections. Public hosting still needs authentication, user isolation and account-level billing controls. Private Docker users can explicitly set VOICE_DEPLOYMENT=private-compose for private peers only. Use this only with loopback port binding and trusted networks. Do not enable it for shared containers.

No daily, hourly, session, lifetime, cooldown or retest quota was found. The latest 100 history rows are a listing limit. The ten-minute memory window protects privacy and memory. Neither restricts new benchmarks. Clean plus all 14 distinct supported conditions can run on an eligible clip. The input list is bounded by the supported set to reject malformed submissions. Decoded and transformed audio must still fit 30 seconds, including slower variants. The 12 MB file limit, signal checks and FFmpeg timeout protect decoding.

Use a single server process. Restarts discard unfinished jobs. Two worker threads and four active jobs limit concurrent resource use. Duplicate active jobs share an ID. Jobs process conditions sequentially. Origin and host checks, credential isolation, explicit Live approval, estimated cost, request tracking and cancellation remain active. A connection failure permits one bounded retry. HTTP 429 stops further conditions and reports numeric Retry-After when provided. HTTP 402 stops for insufficient credits. Network timeouts do not trigger automatic paid resubmission. Provider account restrictions always apply. Local estimates are not invoices.

## multilingual-6

GET /api/config includes capabilities keyed by provider language, modelInstalled (files and runtime present), modelRevision and normalizationVersion. New runs retain both version identifiers. A successful scored row exposes processingMode (unicode, experimental, review or missing reference), semanticCoverage (partial or unsupported) and a nullable diagnostic. Enhanced is null when unresolved. Diagnostic fields include modelReady, reasons, coverage, comparable, total, unresolved, ambiguous, differences, proposed, spans and columns. Offsets are zero-based half-open Python Unicode code point ranges in each original. Current columns contain canonical tokens and source offsets or null for a gap. Optional reviewOnly data includes directional candidate ranks, beam membership, completeness and other Roman spellings. These fields never change scoring. Method, language, support, ambiguity and failure describe each proposal. Metrics-only history strips columns and spans. Missing fields on historical rows are expected. CSV appends coverage and model metadata to its original columns.

## multilingual-7

Cross-script rows retain null enhanced scores. diagnostic.language and routeSource identify the shared configuration or audio hint. diagnostic.score adds errors, projectedCer, projection, characterErrors, evidence and unresolvedWords. romanizedCer is null for a mixed projection. profiles.enhanced.estimate is optional and experimental, with rows, expected, wer, cer and reference denominators. Historical reports need no migration. CSV appends separate experimental fractions and route information.

## multilingual-8.1

New runs use normalizationVersion multilingual-8.1. Experimental score.method is v8-context-2. Existing strict, normalized and enhanced profiles keep their shapes. Numeric ambiguity can leave enhanced scores or diagnostic columns null. Check warnings, risks and original text. Changed negative particle classes can produce a negation review flag.

- POST /api/validation/plan accepts a schema 1 manifest with 1–1000 unique cases. Returns policy, costs in INR and planned requests. The optional speech=true query estimates synthetic usage without sending content.
- POST /api/validation/text accepts one case from [the example manifest](v8-fixtures.json). A nonblank reference is required, and an empty hypothesis is valid. Schema errors return 422. No provider request or history write.
- Responses add strictCer and normalizedCer alongside strictWer and normalizedWer as fractions. Missing denominators give null. The profile selects enhanced, experimental or review for wer and edit counts. projectedCer applies to experimental projections. Inspect unresolved and flags separately. No raw transcript is included in the validation result.
- POST /api/validation/speech is billable. It requires personal mode and explicit X-Confirm-Synthetic header value paid. Missing authorization returns 403. Configuration and budget checks apply before synthesis. See [usage and privacy](../VOICEBENCH_V8_IMPLEMENTATION_REPORT.md).

## multilingual-9 and study schema 2

The normalizationVersion remains multilingual-9. Current experimental diagnostics use v10-context-1. Do not pool these with archived v9-context-1 estimates. Retained earlier reports keep their original scores. Diagnostic score can be absent when protected values conflict even if columns exist. Existing Studio reports and schema 1 endpoints retain their formats.

POST /api/validation/study accepts [schema 2](v9-annotations.md) JSON in personal mode. Add ?check=true to validate without scoring and get the dataset fingerprint. Default response includes datasetVersion, fingerprint, policy, context, definition, model revision, runtime, installed, evaluated, unscored, skipped, requests, estimatedINR, ms, limitations, rows and groups. Model installation checks file presence and runtime. Actual model loading verifies pinned artifacts. Cross-script row modelFailure covers missing or failed model readiness.

Rows use the schema 1 lexical rates, selected profile and edits with extra decision, labels, flags, warnings, reasons and nonliteral spans. Offsets are half-open Unicode code point indices into original strings. Groups use dimension, partition and value with [defined rates](methodology.md). The SHA-256 digest covers the validated object including defaults, labels, version and private notes, sorted by ID with sorted JSON keys, compact separators and UTF-8. Order of cases is immaterial. The digest is not a signature.

One active scoring request per process. Personal access checks apply. Errors include 403 for disallowed access, 409 for busy, 413 for body limit and 422 for invalid data or detected overlap. No provider fallback or history write. Keep metadata free of personal data. A browser timeout does not guarantee server cancellation.
GET /api/config adds localStudy. The Datasets study picker requires both this flag and localhost or 127.0.0.1. The client rejects redirects and the server rejects nonpersonal study submissions before scoring.

## Local and optional text review

POST /api/hybrid accepts JSON with reference and hypothesis (1–1,000 characters), language (hi-IN or mr-IN), and optional booleans sarvam and groq, both false by default. Use direct personal access. Sending either text externally requires X-Confirm-Text set to share. Missing permission or exceeded cloud budget returns 403. Invalid input returns 422. Provider failures can return HTTP 200 with unavailable evidence. Inspect each provider status. Sarvam uses SARVAM_API_KEY and Groq uses GROQ_API_KEY with GROQ_MODEL=openai/gpt-oss-20b.

The response separates strict and normalized metrics, protected fields, localReview, archived-policy v9 analysis and optional provider evidence. local-fields-3 governs new warnings only. Frozen diagnostics, historical flags and saved scores retain their versions. A possible match still needs review. CSV and Markdown summarize results. JSON can contain private original text.
