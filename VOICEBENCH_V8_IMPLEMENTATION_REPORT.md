# VoiceBench AI Multilingual V8 implementation

Branch `test/multilingual-v8` at 71b9ac5 plus local changes. V7 and V6 remain at 8be1226 and 49e8fdd. No dependency, model or database migration.

## Scoring decisions

1. `backend/multilingual.py` preserves original input, performs Unicode and numeric canonicalization separately and checks command polarity, money and marked terms. `backend/context.py` compares ordered structured fields on each side. Differences in formatting can prompt review. A replacement of two long alphabetic spans in compatible scripts is a potential semantic change. This includes ultrasound versus echocardiogram even with no marked terms. The earlier missing alert was consistent with an empty critical list. Short, inflected, mixed-script and many other substitutions remain outside this heuristic.
2. `backend/routing.py` uses configured language or audio metadata, otherwise unknown. Each side independently records original code-point offsets, script transitions, protected IDs after markers, negator class, prediction, bounded alternatives and revision. The context is local and rule-based. No sentence model, opposite-text candidate selection or paired rewriting. The existing optional CPU IndicXlit session supports hi, mr, bn, gu, pa, ta, te, kn and ml. Missing models leave literal and applicable rule evidence. Unsupported scripts may still give a literal diagnostic with unresolved edits. Check reasons before interpreting any estimate.
3. `backend/crossscript.py` groups variable-length amount phrases into canonical words with shared offsets. A scoped Hindi or Marathi negative particle can agree across scripts only within its class. Hindi prohibitive and declarative forms remain distinct. For longer final ā spellings, require the native vowel, reverse prediction ending aa, shorter spelling in the top three reverse candidates, and independent exact forward agreement for word credit. Up to 24 such probes per side in addition to existing bounded caches. No generic nasalization, vowel or consonant deletion. Original model readings remain visible.
4. Alignment minimizes unit word edits with supported matches preferred on ties. Literal, proposed, unresolved and different columns are distinguishable. Experimental WER divides substitutions plus insertions plus deletions by canonical reference words. Bounds recompute edits accepting unresolved pairs or allowing only literal equality. These are policy scenarios, not confidence intervals. Projected CER uses fixed independent projections including spaces and their reference character count. Projection can disagree with WER. Same-script strict, Unicode and supported enhanced scores remain separate.
5. `backend/main.py` preserves lexical results on analysis exceptions. Existing Studio, stress, audio dataset and retest execution share enrich and profiles. Reports, model comparison, heatmap, local analyst, fingerprint, thresholds, history and summaries retain their existing validated profiles. Experimental results stay out of authoritative rankings and boundaries. Report.tsx shows denominators and preserves version checks, JSON, CSV, Markdown and print/PDF behavior. Metrics-only history strips span and transcript details. No new standalone dashboard or semantic classifier.

## Provider decision

Sarvam REST uses HTTPS POST at api.sarvam.ai with server-side subscription authentication. Inspected SDK surfaces and official contracts. Only synthesis and transcription were exercised live.

| Operation | Contract and restrictions |
|---|---|
| [Speech synthesis](https://docs.sarvam.ai/api-reference/text-to-speech/convert) | /text-to-speech, text_to_speech.convert. JSON text, language_code, bulbul:v4-flash, WAV 16000 Hz. Base64 audios. Provider accepts up to 2500 characters. |
| [Speech recognition](https://docs.sarvam.ai/api-reference/speech-to-text/transcribe) | /speech-to-text, speech_to_text.transcribe. Multipart file, language_code, saaras:v4, transcribe. Returns transcript and detected language_code. REST up to 30 s. Roman translit, codemix, verbatim and translate change output conventions. |
| [Language detection](https://docs.sarvam.ai/api-reference/text/identify-language) | /text-lid, text.identify_language. JSON input up to 1000 characters, language_code and script_code. A single label cannot disambiguate every switch. |
| [Transliteration](https://docs.sarvam.ai/api-reference/text/transliterate-text) | /transliterate, text.transliterate. Input, source_language_code including auto, target_language_code. Returns transliterated_text. Sentence input and spoken formatting do not establish semantic equivalence. |

Synthesis and transliteration target bn, en, gu, hi, kn, ml, mr, od, pa, ta, te with -IN suffix. Existing STT selector additionally includes as, ur, ne, kok, ks, sd, sa, sat, mni, brx, mai, doi and unknown. [Published prices](https://www.sarvam.ai/api-pricing) used for estimates are ₹2 per thousand synthesis characters and ₹0.49 per STT minute, or the higher configured STT rate. Text identification and transliteration were considered at ₹0.35 and ₹2 per thousand characters respectively. Account-specific charges and balances are unverified.

Remote processing offers broader context but introduces network latency, external disclosure, commercial service terms and potentially changing outputs. No provider guarantee of word equivalence was identified. Kept evaluation local with the existing pinned CPU export and [attributions](THIRD_PARTY_NOTICES.md). No additional model license or training data. The community export lacks certified checkpoint parity. External text methods were not latency-tested. The local run demonstrates Windows and Python compatibility for this installation only.

## Reproduce in Windows PowerShell

Use fresh output files. Stop any old test server on 8799 before Playwright. Run the app with the model-enabled interpreter for full diagnostics.

~~~powershell
# Run from the repository root
$py = "$env:LOCALAPPDATA\VoiceBenchXlit\Scripts\python.exe"
& $py -m pytest -q
& $py -m pytest backend/integration_xlit.py -q
& $py -m ruff check backend
& $py -m ruff format --check backend
& $py -m pip check
& .\.venv\Scripts\python -X utf8 -m pip_audit --disable-pip --no-deps -r backend/requirements-xlit.txt
& .\.venv\Scripts\python -m bandit -q -r backend -ll
npm.cmd --prefix frontend audit
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend test
& $py -m backend.validation docs/v8-fixtures.json "$env:TEMP\v8-replay.json"
& $py -m backend.synthetic docs/v8-speech.json "$env:TEMP\v8-plan-new.json"
& $py -m uvicorn backend.main:app --host 127.0.0.1 --port 8765
~~~

The baseline was captured with the runner present before changing V7 scoring. Use the archived JSON for comparison. The current runner evaluates the current policy.

## Datasets and payment boundary

Leave audio upload unchanged. In Datasets open Text validation and synthetic speech. Import schema 1 JSON with unique case IDs and reference, hypothesis, language, category, partition, source, validation, relationship and optional critical labels as in docs/v8-fixtures.json. Limits are 1000 cases and 500 characters per string. Text-only sends pairs to the local backend. No external call or history write. Inspect results by language, category and case before exporting JSON. Use non-sensitive IDs, category and provenance as reports include them.

Paid mode requires a new import, local authorization, an estimated spend limit and confirmation. Only the intended text goes to TTS and generated audio to STT. Labels from the original hypothesis are discarded. Browser cancellation takes effect after the current case. Resume skips completed attempts including failed rows. Reloading clears progress. Inspect account usage after uncertain network failures.

Optional CLI command below **incurs charges**. The recorded smoke has already run. Do not repeat just to reproduce offline tests.

~~~powershell
& $py -m backend.synthetic docs/v8-smoke.json "$env:TEMP\v8-new-paid.json" --live --max-inr 0.50 --workers 1 --timeout 30 --retries 0
~~~

Default dry plan budgets one 30 s STT window per case, per attempt. Max 4 workers, 3 retries, 120 s request timeout. Only 429 is retried, with bounded waits. Long or invalid Retry-After stops the case. Ctrl+C stops new requests without interrupting an in-flight HTTP call. Caps cover estimates, not provider rounding or invoices. The CLI can continue other cases after errors. For explicit retention add --retain-synthetic only with public synthetic material. Reuse the same inputs and flag with a fresh output path to resume from content-addressed audio and transcript caches under %LOCALAPPDATA%\VoiceBenchSynthetic\v8. Cache is plaintext and separate from recordings. Default runs store neither. No raw provider error bodies or credentials in usage reports.
