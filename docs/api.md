# VoiceBench AI local API

**Find where speech AI breaks.** VoiceBench AI uses Sarvam AI for live transcription. [Divij Kulkarni](https://github.com/divijkulkarni/Sarvam-Hackathon) maintains the project under the [MIT License](../LICENSE).

Interactive schema at /docs. GET /api/config returns capabilities and a boolean key check. GET /api/demo returns a text fixture. POST /api/inspect, /api/preview and /api/runs take multipart file and settings (JSON string). Preview accepts label. Example settings for a free fixture run

```json
{"source":"Sample","reference":"Kal morning","levels":["20 dB","10 dB"],"seed":42}
```

Poll GET /api/runs/{id} until complete, partial, failed or cancelled. GET /api/runs lists the latest 100 saved results. POST /api/runs/{id}/cancel with an empty JSON object requests cancellation without deleting a completed result. DELETE /api/runs/{id} requests cancellation between conditions or deletes a finished run. Active identical submissions share an ID. Live requires explicit approve=true and a backend key. Calls are sequential per run. Only connection establishment errors trigger a retry. Check billing before manual retries. A 429 stops further conditions.

The [Sarvam REST reference](https://docs.sarvam.ai/api-reference/speech-to-text/transcribe) recommends saaras:v4. v3 is legacy. Both expose transcribe, verbatim, codemix, translit and translate. Request language unknown for detection or select one of 23 codes. Authentication uses api-subscription-key. WAV is sent to /speech-to-text. v4 accepts 50 keyterms up to 64 characters each. Word timestamps are available on v4 except translation. Language probability is not transcript confidence. This client requests neither timestamps nor confidence.

The [FAQ](https://docs.sarvam.ai/api/speech-to-text/faq) lists REST 30 s, asynchronous jobs up to 20 files of 2 hours each, and continuous streaming. Pay as you go REST and batch limits are 150 and 20 requests per minute respectively. Check your dashboard and [pricing](https://www.sarvam.ai/api-pricing). This application uses short REST calls only. [Sarvam chat](https://docs.sarvam.ai/api/token-factory/chat-completions) is a possible future analyst. Current analysis is local.

Use docker compose up --build for the optional local container. Compose binds loopback and stores SQLite in a volume. Keep one Uvicorn process because jobs are in memory. Before public use add authentication, user isolation, TLS, accounting, global quotas, durable jobs, hardened decoding and a reviewed retention policy.

The browser supports explicit Live initiation. For a separate paid check, python -m backend.live_check --confirm-paid uses one existing sample.wav. Run only with approval. No paid requests in test.ps1.

## Usage policy

Direct loopback requests in auto mode have no default job spending ceiling, condition quota or 90 POSTs per minute throttle. Both client and server must use loopback addresses. The server decides the policy. API clients receive null for each absent cap or budget from /api/config. An empty or missing MAX_REQUESTS or MAX_INR disables that personal limit independently. Positive values opt into a ceiling. Invalid values disable paid runs. Restart after editing. Studio and Stress Lab check enabled limits before confirmation. Dataset Builder checks the whole batch in the UI and submits one server job per clip.

For any shared service, reverse proxy or tunnel set VOICE_DEPLOYMENT=protected, including proxies that strip forwarding headers. Nonlocal, forwarded and unknown connections default to protection. Default protected ceilings are 10 requests and ₹3 per job with 90 POSTs per minute per process. Positive environment settings override their corresponding job defaults. These are per-job protections. Public hosting still needs authentication, user isolation and account-level billing controls. Private Docker users can explicitly set VOICE_DEPLOYMENT=private-compose for private peers only. Use this only with loopback port binding and trusted networks. Do not enable it for shared containers.

No daily, hourly, session, lifetime, cooldown or retest quota was found. The latest 100 history rows are a listing limit. The ten-minute memory window protects privacy and memory. Neither restricts new benchmarks. Clean plus all 14 distinct supported conditions can run on an eligible clip. The input list is bounded by the supported set to reject malformed submissions. Decoded and transformed audio must still fit 30 seconds, including slower variants. The 12 MB file limit, signal checks and FFmpeg timeout protect decoding.

Two workers and four active jobs limit concurrent resource use. Duplicate active jobs share an ID. Jobs process conditions sequentially. Origin and host checks, credential isolation, explicit Live approval, estimated cost, request tracking and cancellation remain active. A connection failure permits one bounded retry. HTTP 429 stops further conditions and reports numeric Retry-After when provided. HTTP 402 stops for insufficient credits. Network timeouts do not trigger automatic paid resubmission. Provider account restrictions always apply. Local estimates are not invoices.
