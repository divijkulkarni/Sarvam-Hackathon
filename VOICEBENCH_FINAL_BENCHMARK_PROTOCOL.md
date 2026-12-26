# VoiceBench V9 real-speech robustness protocol

**Planned experiment only. No recordings or findings are represented here.** The question is how much the same utterance changes under controlled additive noise, which information changes and how often a comparison cannot be resolved.

## Freeze the design before seeing hypotheses

1. Aim for 25 distinct clips from five consenting adult speakers (five each, permissible range 20–30 clips). Cover Hindi, Marathi, Hindi-English and Marathi-English across speakers. For 25 clips, assign one clip of each type per speaker and rotate the fifth type. Include everyday conversation and English loanwords. Include names, identifiers, negation, numbers, currency, weekday/time, medical vocabulary and switching within an utterance. Use fictional details. Preassign clip and speaker codes, language, category, critical spans and expected values. Keep inspected development cases outside the test. Record deviations and missing groups.
2. Obtain documented permission for recording, local evaluation, noisy derivatives, transfer to Sarvam, retention period and deletion procedure. Obtain separate permission for any public playback or quoted text. Keep identities separate. Exclude sensitive content and speakers who decline. Check withdrawal and service handling requirements before upload.
3. Record clean, intelligible speech under consistent mic placement and gain. Prefer 5–15 seconds, mono PCM WAV at 16 kHz, under the 30 s limit. Inspect Evaluate Speech warnings, silence, clipping and truncation. Resolve exclusions before scoring. Preserve the same source bytes for all conditions. Record SHA-256 hashes privately.
4. Two fluent listeners independently transcribe the actual clean recording before seeing provider text. Reconcile wording, script convention, punctuation, code switches, units and digits, adjudicating disagreements by listening. Freeze one verbatim reference per clip and its annotations. Keep alternative spellings in review notes. Never revise a reference to agree with output. Flag unresolved audio before enrollment.
5. Record the actual working-tree snapshot including uncommitted changes, environment, FFmpeg version, IndicXlit revision/readiness, multilingual-9, v9-context-1, review-2 and input normalization switches. Preselect one model and mode (proposed saaras:v4, transcribe), language policy (unknown with audio detection, record returned route per row), no prompting/keyterms, identical critical terms per clip across levels. Keep digit and punctuation normalization on and filler removal empty. Lock settings and any chosen WER threshold before the run.

## Budget and explicit approval gate

Use Evaluate Speech / Stress Lab one clip at a time. Dataset mode currently passes an empty levels array. Select Pink, seed 42 and only 20 dB, 10 dB and 5 dB. Clean is included automatically. This gives 4N planned transcriptions (80–120). Estimate minutes as 4 × sum of decoded clip seconds / 60. Multiply by the verified INR/minute rate and account separately for provider minimums, rounding, taxes or retries. The application default of ₹0.49/min is configurable. For illustration only, 25 ten-second clips imply 100 planned calls, 16.67 minutes and about ₹8.17 at that setting.

**Stop until the owner rotates the exposed key, confirms consent, verifies pricing and explicitly approves the exact audio transfer, call limit and total spend cap.** Check per-run limits and maintain a separate cumulative ledger. SarvamProvider.transcribe can retry a connection error once. A logical job count may differ from network attempts or billed requests. Stop on unknown billing, unexpected settings, failures or risk of overspending. Reconcile usage before any separately approved retry. No paid execution is authorized by this protocol.

## Preflight and reproduction

From the repository root in PowerShell, use the already installed model environment. Stop any previous server on this port first.

```powershell
npm.cmd --prefix frontend run build
$py = "$env:LOCALAPPDATA\VoiceBenchXlit\Scripts\python.exe"
& $py -m uvicorn backend.main:app --host 127.0.0.1 --port 8765
```

Open http://127.0.0.1:8765. Explore Demo is illustrative text only. Use Evaluate Speech to check language, local model availability and audio quality. Sample permits local preview and blocks audio submission. A text fixture is never evidence for a speech claim. Advanced → Settings shows the configured rate. Do not start any paid run during preflight.

## Execution and capture after approval

1. Use a fresh session. Select Stress Lab → Quick and Live. For the planned auto-detection protocol keep Input language on Auto detect for all clips. Record intended language separately. If studying explicit Hindi or Marathi hints, pre-register that as a different experiment. Do not silently switch hints after a poor result.
2. Use the same fixed model and mode above. Upload the approved source, paste the checked reference, enter predeclared critical phrases and assign an anonymous run name such as S01-C01. Confirm four requests, settings, source duration and estimate for each clip before approving. Clear any demo text or previous clip metadata.
3. Open Results and inspect each condition. Export one full JSON per clip, plus optional CSV. Maintain a private ledger with speaker code, clip code, language group, category, reference review status, source hash, run ID, completion and billed cost. Keep permission records and identifying details outside the shared analysis. If identifiers or sensitive information occur, share only consented or suitably redacted material.

- Shuffle clip order once and retain it. Use Live only. Run the four rows together for each clip. The backend decodes mono 16 kHz, creates seeded noise scaled by full-clip RMS × 10^(-SNR/20), peak-limits by common rescaling and encodes PCM16. Fixed seed reuses noise patterns. SNR is nominal full-clip SNR, including silence. Clean runs first and levels follow fixed app order, so time/order and shared noise can confound results.
- Export full JSON immediately to restricted storage before leaving each run. Metrics-only history omits text, spans and columns. CSV is a summary. Check row labels, input hash, route, settings, run ID, timestamp, reference, raw hypothesis, latency, status, warnings, flags and cost. Record failed, skipped and withheld rows separately. Reconcile actual provider usage with estimated spend once per run, avoiding repeated CSV cost totals. Mark unavailable actuals unknown.
- Have two fluent reviewers independently judge suspected changes against clean audio, frozen reference and raw output, blinded to noise level where possible. Adjudicate disagreements. Check even zero-edit proposals and unflagged critical spans, especially weekdays, retroflex sounds, amounts and negation. Classify script/spelling only, verified recognition change, critical value change, evaluator limitation or inconclusive. Keep parser ambiguity and unverified suggestions separate. Preserve the original metrics.

## Analysis and demonstration

For each level give planned, attempted, successful, failed, skipped, scorable and paired counts. Report request failures / attempted and unsuccessful recognition (empty or unintelligible output among completed responses) separately. Report clips with verified critical changes / reviewed clips containing critical spans and raw flag counts separately. If using a WER failure limit, name the score and report exceedances / scored rows. A single crossing does not define a general failure threshold.

Report strict WER and CER, normalized WER and CER, and separately experimental WER on eligible rows only. Compute micro rates as summed edits / summed reference units and macro rates as mean clip rates. Show substitutions, insertions, deletions, canonical literal matches, proposals by match class, unresolved columns, lexical differences and protected flags. Use diagnostic.score.evidence for experimental counts. Include unresolved edits in the experimental numerator. Report withheld counts and reasons. Never pool lexical and experimental rows. Show latency median, ranges, estimated and billed cost where available.

Compare each noise level with Clean on the same eligible clips, including paired percentage-point changes and paired sample counts. Also show the intersection across all levels, speaker and language breakdowns and route switches. Treat repeated variants as dependent. Avoid broad accuracy claims from a small convenience sample.

Demo only after collection. Show the design and denominators, then measured per-level results, one permitted paired example and the reviewer rationale. Include an ambiguous or stable example where observed. Report flat or improved performance honestly. Distinguish provider behavior from limits of the evaluator and this single noise type.
