# VoiceBench V9 assisted evaluation

## Release recommendation

Keep automatic scoring frozen. Enable the assisted panel for manual review. On a small synthetic Hindi and Marathi check, every combination missed some equivalent texts. The two cloud providers agreed even on an ambiguous homophone. None of these results establishes speech recognition accuracy.

## Run a review

Run the current backend and rebuilt frontend on a personal deployment. Open a result, expand **Experimental assisted review** under Transcript comparison, confirm Hindi or Marathi and select **Review locally**. Unknown routes require a language choice. The panel recomputes the selected original pair with default normalization and the selected language. Studio-specific filters, custom marked phrases and historical settings remain in the original report.

To send text, select Sarvam, Groq, or both for one review and use **Send authorized text and review**. Both original strings go to each selected provider. No audio or previous runs go with them. Consent resets after submission. The panel never writes the response to run history. A downloaded review contains both transcripts and returned evidence. Treat it as sensitive. Keep keys backend-only in the ignored .env. Set GROQ_MODEL to `openai/gpt-oss-20b`. There is no fallback model.

POST /api/hybrid accepts JSON fields reference, hypothesis, language (hi-IN or mr-IN), sarvam and groq. Text is limited to 1–1,000 characters per side. Both booleans default to false. Cloud requests require the X-Confirm-Text header with value share. The endpoint uses the existing personal deployment and same-origin guards. Only enable this on a trusted personal host. This is separate from the speech run budget.

## What the result means

- Strict and normalized WER divide word edits by reference words. CER divides code-point edits by reference code points including spaces. Empty normalized references remain unscored. Each profile carries its own denominators. The V9 diagnostic retains canonical referenceWords and romanizedCharacters for its projected text. Check projection before comparing CER.
- The new field parser runs separately on each original text. It retains fractional precision, units, signs, the original text and ordered evidence. Ambiguous number words require additional cues. Grammatical do and दो in rahne do produce no amount. A spoken point followed by individual digits keeps zeros. Ambiguous fractions are deferred. A different displayed precision can be reported even when Decimal values agree.
- Negation classes, identifier case and leading zeros, weekday and month identities, dates, clock times and relative terms are review signals. A kal marker preserves ambiguity. A different marker can warrant review without proving which day was meant. Limited फ/फ़ variation yields an orthographic candidate. No global nukta removal occurs.
- Original V9 warnings remain visible even when the new parser disagrees. V9 counted दो in रहने दो as 2 and missed nahee. In the frozen statistics, 80/80 identifier negatives were unscored **and** 80/80 already had flags. Mixed digit codes trigger numeric ambiguity in multilingual.analyze. Withholding the experimental score did not erase strict edits or the context.fields identifier warning. The new panel surfaces the identifier discrepancy independently.
- IndicXlit proposals remain diagnostic. Sarvam converts each side independently, then compares each output to the other original using NFC and case folding. Matching both outputs in a common script can indicate a collision. Digit, punctuation, Latin word and possible capitalized name changes are heuristics. Native names and medical terminology still need human review.
- Groq receives two untrusted JSON strings and language, no labels or tools. The server checks model, completion, schema, classifications, consistency and quoted substrings. A valid response can still be linguistically wrong or influenced by the text. Never act on its instructions. No hosted answer changes WER, clears a protected difference or establishes a match. All nonidentical pairs require review, even when providers agree.

## Controlled live comparison

The same 22 synthetic pairs (14 Hindi, 8 Marathi) were replayed across all configurations. Labels are development judgments. No private audio, saved transcripts, reserved records or bulk datasets were sent. There were 9 expected matches, 11 different pairs and 2 ambiguous isolated words. The numbers below count review suggestions.

| Configuration | Possible match among 9 positives | Protected discrepancy among 11 negatives | Possible lexical difference among 11 negatives | Unresolved among 11 negatives |
|---|---:|---:|---:|---:|
| Local fields and V9 | 1 | 8 | 0 | 3 |
| Local plus Sarvam | 4 | 8 | 0 | 3 |
| Local plus Groq | 6 | 8 | 2 | 1 |
| Local plus both | 5 | 8 | 1 | 2 |

Both isolated cases remained unresolved in all four configurations. No negative received a possible match. There were zero automatic matches among all 22 nonidentical pairs by design. The difference between 5 and 6 suggestions is too small to rank providers. Sarvam exposed a common projection collision on फ़ाइल / फाइल. The combined review stayed unresolved despite Groq support.

On these 22 pairs strict micro WER was 62/64 and CER 278/328. Normalized micro WER was 60/64 and CER 276/328. V9 produced a cross-script score for 13/22, totaling 18/42 canonical word errors, with one zero-edit row. The other nine have no experimental score. Comparing these different denominators as an improvement would be misleading.

- Sarvam produced रिवर्स for both reverse and rivers. Groq accepted both in isolation. The driving sentence had contextual support. For two rivers meet here the local parser saw two but missed टू, and Groq classified transliteration as translation. This was a false protected discrepancy.
- Sarvam reproduced the complete medical sentence in both directions. Groq incorrectly classified Monday and cholesterol as translations while describing transliteration. The panel showed a conflict.
- Sarvam returned Udyada meeting chhe for उद्या meeting आहे in the probe. Successful transport did not guarantee reliable Marathi conversion.
- The local parser distinguished ₹500.05 from ₹500.50 and preserved point five milligrams as 0.5 mg. Equal values alone leave lexical comparison open. Neither decimal Groq answer passed validation.

## Provider observations and costs

| Provider | Synthetic benchmark | Median elapsed including pacing | Probes |
|---|---|---:|---|
| Sarvam | 41 successful calls, 537 characters | 943 ms | 4 successful calls, 67 characters |
| Groq | 16 valid out of 22 calls, 11,845 input and 3,388 output tokens reported | 8,625 ms | 1 valid out of 2, 1,131 input and 359 output tokens |

Sarvam skipped two text sides with no letters and reused one cached conversion. The probes exercised en-IN to and from hi-IN and mr-IN. Groq validated 12/14 Hindi and 4/8 Marathi benchmark answers. Five benchmark HTTP 200 responses failed validation (decimal, amount, marathi, dose, code). The time example returned HTTP 400. Raw failures were discarded, so their precise causes are unknown. There were no observed 429s. Offline tests cover throttling, transient errors and timeouts.

Including probes, estimates were ₹1.208 for 604 characters and $0.00355484 for reported tokens at uncached input rates. Failed requests without usage, discounts, taxes and account terms can change billing. The server uses one lock per provider per process, minimum intervals of 1.1 and 10.5 seconds respectively, a 6-second connection timeout and 22-second operation timeout. It permits one retry for connection failure, 503 or short 429 backoff. Quotas depend on the account. This pacing does not coordinate separate workers or enforce daily quotas. Sarvam caches successful conversions only within the request or synthetic collection.

## Offline VCRD results

The field parser alone ran over 7,000 development and 1,500 regression rows. These sets were inspected during debugging. Counts measure flags against existing synthetic labels and include ambiguous review markers. They are unsuitable for an independent validation claim.

| Expected field | Development flagged | Regression flagged |
|---|---:|---:|
| Negation | 250/250 | — |
| Number | 190/190 | 30/30 |
| Currency | 20/20 | 10/10 |
| Quantity | 80/80 | 10/10 |
| Temporal | 80/80 | 100/100 |
| Identifier | 80/80 | — |
| Named entity | 0/100 | — |

Eight of eight orthographic positives received a candidate. Among equivalent numeric pairs 14/580 development and 0/140 regression pairs still triggered a flag. Among transliteration positives 50/4,901 and 9/1,138 triggered a flag. Grammatical particles, count nouns, code-like phrases and Marathi ambiguity remain difficult. The parser does not resolve negation scope generally, validate all calendars or identify arbitrary names. The 20 regression meaning-preserving nonlexical examples all triggered flags. Review these before considering any promotion.

The 149,207-record baseline remains separate, including 381/1,138 VCRD transliteration positives accepted and 18/90 cross-script negatives rejected with 72 abstentions. This work introduces no new automatic acceptance threshold. Independent, blinded bilingual review with collision and critical-change negatives is needed before using any new evidence for scoring.

## Reproduction and sources

From the repository root with the IndicXlit environment installed, run `python -m backend.hybrid_benchmark` to replay the local synthetic log and calculate field statistics. Only `--live` collects missing synthetic cases and can incur charges. The local folder `reports/hybrid_v9/` contains probes.jsonl, synthetic.jsonl, summary.json and cases.json. Logs contain synthetic text and sanitized metadata. Replays use the stored answers. New hosted samples may differ even with temperature zero. The integration module and private logs are excluded from the public edition. Run the included checks with the instructions in the [README](../README.md).

Provider contracts and estimates use [Sarvam transliteration](https://docs.sarvam.ai/api-reference/text/transliterate-text), [rates](https://docs.sarvam.ai/api/getting-started/rate-limits), [pricing](https://docs.sarvam.ai/api/getting-started/pricing), [Groq structured outputs](https://console.groq.com/docs/structured-outputs), [GPT-OSS-20B](https://console.groq.com/docs/model/openai/gpt-oss-20b) and [Groq limits](https://console.groq.com/docs/rate-limits).

The cardinal tables use Unicode CLDR [Hindi](https://raw.githubusercontent.com/unicode-org/cldr/main/common/rbnf/hi.xml) and [Marathi](https://raw.githubusercontent.com/unicode-org/cldr/main/common/rbnf/mr.xml) spellings with additional variants. Copyright © 1991–2026 Unicode, Inc. See the [Unicode notice](UNICODE-LICENSE.txt).
