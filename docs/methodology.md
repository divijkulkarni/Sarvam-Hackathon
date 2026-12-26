# Measurement protocol

Strict scoring preserves code points and case. Word splitting collapses whitespace. CER includes every space, punctuation mark and combining code point. Grapheme distance uses Unicode extended clusters via regex X. Normalized scoring uses NFC, case folding, whitespace collapse, optional decimal digit folding and punctuation replacement except punctuation between digits, dots before digits, minus hyphens before numeric or currency expressions and % or ‰, plus optional explicit filler removal. No number-word or script equivalence is assumed. Translation is always unscored. Use a separate compatible reference for each script.

RapidFuzz computes minimum unit-cost Levenshtein edits. WER = (substitutions + deletions + insertions) / reference words. Insertions can raise it above one. CER and grapheme ratios use corresponding reference lengths. Blank references are unscored. Empty output against nonempty input deletes all tokens. Precision and recall divide aligned matches by output and reference lengths respectively. Exact string inequality defines sentence error. Micro pools edit and word counts. Macro averages scored clips equally. P95 uses nearest rank. Failures are separate.

Latency covers the provider method, including network waits and connection retry. RTF divides this by the actual submitted duration. Queue, preparation, postprocessing and full worker time are returned in seconds. Sample latency is unavailable.

FFmpeg decodes mono 16 kHz. RMS below .003 in a 20 ms frame counts as silence. Absolute samples at least .999 count as clipped. Quality measurements refer to decoded audio. Original metadata is included when libsndfile reads it. Noise uses seeded Gaussian samples, optionally shaped with inverse square root frequency magnitude. Set noise RMS to full-clip RMS / 10^(SNR/20). Scale the sum uniformly if peak exceeds .98. SNR is relative to the entire original signal including existing noise. No ambient SNR is inferred. Reusing a seed pairs noise across levels. Other conditions use FFmpeg atempo, 300–3400 Hz filtering, 0.2 gain or 4× gain with clipping at .99. Effects are separate. Slow variations over 30 s fail explicitly.

The first scored clean or descending SNR point above the WER limit is the observed failure. A previous pass bounds the interval. Missing rows cannot establish a crossing. The chart uses ordered categories, with speed and effects shown separately as points. No interpolation or significance inference. A repeatable regression comparison requires matching decoded audio, scoring settings, annotations, source, reference, noise and seed. Do not generalize repeated variants to new speakers.

Critical flags compare exact phrase counts and digit/command tokens. They are review cues, not semantic proof. Manual language tags follow normalized words in order. A switch is affected when either adjacent token is substituted or deleted. Insertions do not affect that statistic. Latin script never implies English.

Version 1.1 caps downmix matrix gain, preserves signed numbers for the risk check, flags selected English month, unit, AM/PM and quantity tokens and reports missing or recovered noise points. These checks do not establish semantic equivalence. Compare like versions.

## Multilingual comparison

New runs record `normalizationVersion=multilingual-9`. History retains the policy and scores originally stored. Version 3 recognizes whole-token Devanagari spellings of “rupee” and “rupees” alongside amounts. Saved v1 and v2 results keep their original scores and cannot be compared directly with v3.

Version 2 recognizes additional rupee spellings including रूपया and रूपए. Invisible joiners and zero-width separators are ignored only when the joined word is a recognized currency marker. A matching prefix and suffix around one amount count once. Adjacent amounts retain their own markers. Monetary decimal text loses only insignificant trailing zeros. A leading minus before the symbol stays with the amount. A bare quantity has no assumed currency. A single missing currency marker on an otherwise equal amount produces one review cue.

Normalized remains the default, with its original configurable scoring. Strict uses the untouched texts. Choose **Evaluation metric** on Results to apply strict, normalized or enhanced scoring to the whole report. WER remains the threshold metric even while inspecting CER. Language tags apply to normalized words only. The dataset summary and history list use normalized WER. Historical records without profiles retain their original summary and boundary, with local strict inspection where available. No stored result is recomputed. Only paired complete scores with matching evaluation versions can show improvement.

Enhanced comparison uses a separate fixed policy. It case folds NFC text, separates punctuation, folds decimal digits and recognizes limited spelling pairs including हज़ार/हजार, पांच/पाँच, पन्द्रह/पंद्रह and नही/नहीं. A descending scale grammar supports selected English, Hindi, Marathi and Romanized expressions including hundreds, thousands, lakh and crore. Valid Indian and western grouping separators are removed. INR markers include ₹, Rs., रुपये and rupees. USD stays distinct. Bare quantities receive no currency. Decimals and signs remain significant. Leading zeros, malformed groups and unsupported sequences may leave scores unavailable. Unrecognized words can remain literal. Check phone numbers, dates, identifiers, ambiguous words and unsupported forms manually.

Version 4 removes the 19-word Roman lookup. A single unknown spelling made the v3 lookup unreliable outside its small vocabulary. Both transcripts now undergo independent Unicode and numeric canonicalization. Script detection counts alphabetic characters, treating Common and Inherited characters as neutral. Mixed scripts with opposing scripts or differing script sets require review. Numbers and currency markers can match across scripts as deterministic entities. Matching lexical scripts use direct scoring. Whitespace boundaries are approximate, particularly for text without spaces. Inspect CER and grapheme error rate in those cases. Combining marks remain part of the grapheme. Lexical availability does not imply semantic coverage.

The diagnostic engine uses a fixed language hint or provider audio metadata for both sides. No language is inferred solely from a script. Numeric and alphanumeric spans, explicit units, currencies and known negatives are excluded from proposals. Unknown language, unsupported characters, failed inference and the per-side limit of 96 distinct model inputs produce review reasons. The bounded cache is local to one side of one comparison. The maximum model input is 40 code points and decoding stops at 48 steps. Native text can receive Roman proposals and Latin text can receive native proposals. English and Romanized Hindi cannot be reliably separated by this model. Original text is always retained in the active run. Proposals affect only the experimental estimate. Beam review annotations do not change scores.

The evaluation focus is Hindi and Marathi, including Romanized text and English code-mixing. In review-2, total canonical columns equal literal + proposed + unresolved + differences + insertions + deletions. Comparable columns equal total minus unresolved. Ambiguous source spans and protected flags are separate. Missing paths have null counts. Historical diagnostic counts may include proposals. Experimental WER counts unresolved pairs as substitutions. These edits alone cannot establish recognition errors. Supported pairs can still conceal changes. Review all critical spans.

The CPU-only model is a third-party INT8 export with greedy decoding and bounded beam alternatives. The review pass adds at most eight directional lookups per eligible comparison. Alternative ranks have no calibrated probability interpretation. The [gate](xlit-gate.md) is closed. No bilingual adjudication or independent parity result establishes equivalence. Transliteration errors are a separate measurement from recognition errors.

Numeric comparisons preserve multiplicity. Confirmed findings indicate differences in explicit values or currency markers under these rules. Negation and nearby command scope, annotated phrases, date and unit tokens, and possible recipient swaps are review cues. They cannot prove intent. The local fingerprint counts edits for the selected profile. Formatting changes can affect lexical WER even with no amount discrepancy.

JSON keeps normalized defaults and adds profiles, evaluationMode, selectedSummary and selectedBoundary. The CSV prefix remains compatible. Legacy wer and cer are normalized fractions. New fraction and percent columns follow the selected mode. Latency uses seconds, RTF is a ratio, SNR uses dB, and the repeated run estimate is INR for the entire job. Text fields starting with formula characters receive a protective apostrophe. Raw transcripts stay out of CSV. Disable Headers and footers in the browser print dialog to omit local URLs.

Replay never retrieves audio. Reupload the same recording and reenter any missing reference. Metrics-only storage drops canonical strings, entities, alignment and risk details. Active reports still contain sensitive information. Protect downloads.

## Historical cross-script policy (multilingual-6)

Units are canonical tokens (an amount is a currency token plus a value token). A pair matches if identical, if the Roman word equals the deterministic Devanagari reading, or if IndicXlit agrees in both directions. WER is (S+D+I)/reference tokens. `upper` accepts identical tokens only; `lower` also accepts every unresolved cross-script pair. Romanized CER compares plain Roman readings with no match credit; it cannot show retroflex/dental contrasts. Neither is validated, and neither fills `enhanced`.

## Cross-script estimates (multilingual-7)

A configured input language takes priority, followed by the provider’s language code for the recording. The same metadata is available to both independent processors. No opposing words guide decoding. With neither hint the route remains unknown. The top-1 model is local. Sarvam [documents text transliteration](https://docs.sarvam.ai/api-reference/text/transliterate-text) including numeral and spoken form options. It does not guarantee contextual word equivalence. VoiceBench does not call that service.

Each token retains its original offsets and a fixed projection. Latin stays literal. Native tokens use an available Roman prediction except for protected fields and short Devanagari readings, which retain deterministic contrasts. CER uses code-point edits on the independently projected strings including spaces. Remaining non-Latin characters cause a mixed-script label. Word-level matching separately credits literal equality, deterministic readings, reciprocal proposals and limited model-corroborated orthographic variants. Longer words can use consonant doubling, vowel spelling or intervocalic glide evidence. Spelling similarity alone never qualifies. These heuristics can miss loanwords and can confuse names or homophones. Inspect the original texts and alignment. WER and projected CER need not agree.

The lower and upper WER values describe scoring assumptions, not statistical confidence. Strict and normalized scores are untouched. Cross-script metrics appear only as experimental estimates. Micro estimates divide summed errors by summed reference words or projected characters and show the number of eligible conditions. They never enter the scored profile, threshold or validated ranking. Retest estimates require matching complete runs and comparable routing. Missing model inputs, ambiguous amounts or long sequences can leave metrics unavailable. Stored v6 reports retain their original policy.

### V7 experimental loanword reading (v7-cycle-1)

For selected Indic scripts the native processor tests an explicit e sign before the final consonant of a closed syllable. It retains one predicted spelling only when both native forms support it and the model’s forward beam returns the expanded form first and contains the original. It never sees the opposite transcript. For a proposed word match the Latin side must independently predict that expanded form. Projected CER uses the native reading before alignment. The original token and greedy proposal remain visible. This limited spelling heuristic can confuse homophones and is excluded from validated scores.

### Multilingual V8 (v8-context-1)

The V7 cycle remains available under the V8 policy. Independently processed spans now record script transitions, identifier context, language-specific negative particles and supported final vowel variants. The aligner treats polarity and vowel proposals as uncertain. Date, time, quantity, phone and identifier differences trigger review even if enhanced scoring abstains. A long lexical replacement can prompt manual review without asserting medical meaning. See [V8 evaluation and limitations](../VOICEBENCH_V8_VALIDATION.md). Historical reports keep their original policy.

### V8.1 safeguards (v8-context-2)

Strict WER and CER are unchanged. For normalized scores, the punctuation filter preserves a leading decimal point, numeric minus signs and percent or per mille marks. This can increase WER when a mark is missing. Case folding still hides case-only edits, so check the originals and strict scores for unit-sensitive work.

Enhanced analysis leaves shorthand decimals such as `.5 mg` unscored for review. A period immediately after the standalone Rs abbreviation remains a currency delimiter. When canonical tokens agree but recognized quantities differ, enhanced scoring also abstains. A changed sequence of recognized Hindi or Marathi negative particle classes prompts review even with equal negator counts. Configured language takes precedence over an audio hint. These checks cannot determine sentence meaning or distinguish all abbreviations.

In validation summaries, exact edit preservation uses only negative cases with an explicit expected count. Unscored targeted cases remain in that denominator. False equivalence and rejection use all negatives, including abstentions. Always inspect the unscored count. Historical reports retain their original calculations.

### V9 protected fields and independent validation

Context v9-context-1 extends the case-sensitive quantity checks to selected electrical and mass units and explicitly marked alphabetic identifiers. Canonical equality with conflicting structured fields now withholds enhanced scoring. A zero experimental edit count with a protected risk is also withheld. The original lexical metrics, warnings and review alignment remain available. Case-folded normalized metrics can still hide case differences. Inspect strict scores and protected flags. These rules can overflag formatting or an ordinary word after a marker.

Schema 2 uses selective-1 to assess the evaluator. The decision rule sees the scoring output before comparison with the answer key. Abstain when the score is unavailable, a substitution is unresolved, the cross-script model is unavailable or failed, or flags accompany zero edits. Otherwise zero edits means accept and positive edits mean reject. Experimental acceptance is a policy prediction. Proposed links can be wrong. Schema 1 still uses the original zero-edit convention, so do not pool these summaries.

For each partition, label-equivalent cases are positives P and different cases negatives N. Pending and review relationships do not enter the decision matrix. TA and FR are positive accepts and rejects. FA and TR are negative accepts and rejects. P and N include their respective abstentions. D = TA + FA + TR + FR.

| Field | Calculation |
|---|---|
| Acceptance precision, recall | TA / (TA + FA), TA / P |
| False acceptance, false rejection | FA / N, FR / P |
| Coverage, abstention rate | D / (P + N), (P + N − D) / (P + N) |
| Selective accuracy | (TA + TR) / D |
| Critical precision, recall | Count intersecting kinds once per sample, divide by all detected or all expected kinds respectively. Include only exhaustive audits, including explicit empty lists. |
| Macro WER and CER | Arithmetic mean of defined sample fractions, including pending pairs with valid text. Report counts separately. Profile groups keep experimental and enhanced scores separate. |

All ratios expose n, d and value. Empty denominators yield null. Macro n is the sum of fractions. WER can exceed one. Language, script, profile, annotation and category summaries stay within partitions. No representative sample or independent sampling units have been established, so no statistical confidence intervals are warranted here. Policy bounds are deterministic scenarios. See the [annotation protocol](v9-annotations.md).

## Reference coverage and contextual review

Word and character match rates count equal items on separate minimum-edit paths divided by the respective reference length. Word tokens split on whitespace. Characters count Unicode code points including spaces. Strict preserves the original text. Normalized uses NFC, case folding and selected digit, punctuation and filler options. Enhanced uses canonical strings when available. Extra output words appear separately and still increase WER. Empty references and missing alignments have no rate. Older runs retain stored scores.

Experimental surface-spans-2 adds a separate Hindi and Marathi review to new rows. The bar counts original reference words once each. Grouped WER counts a supported suffix group or complete typed quantity as one unit, charges unresolved columns and extra units as edits, and withholds the estimate on protected warnings or numeric uncertainty. Model proposals carry no recognition credit in match rates or lexical scores. The v10-context-1 diagnostic keeps its original tokenization. Local evaluation remains the default. Select transcribe for native writing, translit for Romanized speech or codemix for mixed writing before recording.

## Audio feedback and comparison views

The inspector uses 16 kHz mono audio and 320-sample frames. Show a silence warning if more than 80% of complete 20 ms frames have RMS below 0.003, a low-volume warning below 0.01 whole-clip RMS, and a clipping warning when more than 0.5% of samples have absolute amplitude at least 0.999. These mirror backend/audio.py. The UI additionally cautions below 0.5 s, fewer than 25 complete analysis frames. This conservative duration cue highlights limited speech context. It is not a validated reliability boundary and does not reject accepted clips.

The input guidance distinguishes Latin and Devanagari letters, including mixed input. It cannot infer language, translation correctness or intent. In Results the selected profile controls reference match rates and condition comparisons. The transcript pair preserves the original strings. Experimental context chips use source spans when available, independently of the selected lexical path. Literal minimum-edit alignment can attach a deletion to a different word. Inspect the alignment and evidence under Technical Metrics. Legacy cross-script WER and projected CER use the saved diagnostic and its projection. The grouped estimate uses the saved units and uncertainty checks, so either method may be unavailable independently. No experimental estimate determines a breaking point.
