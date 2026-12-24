# VoiceBench AI local API

**Find where speech AI breaks.** VoiceBench AI uses Sarvam AI for live transcription. [Divij Rahul Kulkarni](https://github.com/divijkulkarni/Sarvam-Hackathon) maintains the project under the [MIT License](../LICENSE).

Interactive schema at /docs. GET /api/config returns capabilities and a boolean key check. GET /api/demo returns a text fixture. POST /api/inspect, /api/preview and /api/runs take multipart file and settings (JSON string). Preview accepts label. Example settings for a free fixture run

```json
{"source":"Sample","reference":"Kal morning","levels":["20 dB","10 dB"],"seed":42}
```

Poll GET /api/runs/{id} until complete, partial, failed or cancelled. GET /api/runs lists the latest 100 saved results. POST /api/runs/{id}/cancel with an empty JSON object requests cancellation without deleting a completed result. DELETE /api/runs/{id} requests cancellation between conditions or deletes a finished run. Active identical submissions share an ID. Live requires explicit approve=true and a backend key. Calls are sequential per run. Only connection establishment errors trigger a retry. Check billing before manual retries. A 429 stops further conditions.

The [Sarvam REST reference](https://docs.sarvam.ai/api-reference/speech-to-text/transcribe) recommends saaras:v4. v3 is legacy. Both expose transcribe, verbatim, codemix, translit and translate. Request language unknown for detection or select one of 23 codes. Authentication uses api-subscription-key. WAV is sent to /speech-to-text. v4 accepts 50 keyterms up to 64 characters each. Word timestamps are available on v4 except translation. Language probability is not transcript confidence. This client requests neither timestamps nor confidence.

The [FAQ](https://docs.sarvam.ai/api/speech-to-text/faq) lists REST 30 s, asynchronous jobs up to 20 files of 2 hours each, and continuous streaming. Pay as you go REST and batch limits are 150 and 20 requests per minute respectively. Check your dashboard and [pricing](https://www.sarvam.ai/api-pricing). This application uses short REST calls only. [Sarvam chat](https://docs.sarvam.ai/api/token-factory/chat-completions) is a possible future analyst. Current analysis is local.

Use docker compose up --build for the optional local container. Compose binds loopback and stores SQLite in a volume. Keep one Uvicorn process because jobs are in memory. Before public use add authentication, user isolation, TLS, accounting, global quotas, durable jobs, hardened decoding and a reviewed retention policy.

The browser supports explicit Live initiation. For a separate paid check, python -m backend.live_check --confirm-paid uses one existing sample.wav. Run only with approval. No paid requests in test.ps1.
