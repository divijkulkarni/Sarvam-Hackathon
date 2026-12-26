# API evidence • 2026-12-23

Checked [transcription](https://docs.sarvam.ai/api-reference/speech-to-text/transcribe), [FAQ](https://docs.sarvam.ai/api/speech-to-text/faq) and [pricing](https://www.sarvam.ai/api-pricing). REST up to 30 s, api-subscription-key, recommended saaras:v4, legacy v3, transcribe/verbatim/translit/codemix/translate. Adapter sends mono WAV and JSON array of v4 hints. Translation is unscored. Language codes are selection capabilities. No assertion of multilingual model accuracy. REST pay-as-you-go rate 150 requests/min at review. ₹0.49/min yields ₹0.245 for 30 s, ₹0.49 for 60 s, ₹0.98 for 120 s, ₹2.45 for ten half-minute clips. Exact invoice rounding unverified.

|Route|Evidence|
|---|---|
|GET config, demo, openapi.json|Shape, fixture, credential flag, schema availability|
|POST inspect, preview|Binary fixtures, malformed input, missing fields, unsupported settings, bounded trim, origin and rate guard|
|POST runs|Approval, budget, key presence, keyterms, invalid model options, deduplication and partial results|
|GET runs and runs/{id}|Async progress, missing ID, private versus retained, restart and transaction checks|
|POST runs/{id}/cancel|Late request preserves completed record. Active cancellation tested via original DELETE path|
|DELETE runs/{id}|Cancel active, delete completed and 404 missing|

HTTP 200 for job retrieval represents successful lookup. Inspect state and row errors separately. Contract tests mock success, malformed responses, read timeout, connect retry, 400/401/402/403/422/429/500/503/504 and recovery. Only connection establishment retries once. Numeric Retry-After is surfaced. No automatic resend on ambiguous failures. Counts measure logical submissions, not separate transport attempts. No fresh live traffic. Previous consented runs are historical evidence only. Use python -m backend.live_check --confirm-paid only with authorization. It uses a temporary store and no transcript output.

OpenAPI exposes multipart settings as JSON text. Full typed result schemas and exhaustive field-by-field endpoint contracts are outstanding.
