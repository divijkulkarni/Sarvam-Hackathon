# VoiceBench AI V9 · controlled hybrid comparison

**Recommendation** — Keep strict and normalized scores authoritative for literal transcription. Default to corrected local review with original V9 available for comparison. Offer cloud evidence on demand. None of the assisted decisions qualifies for automatic grading.

The local control increased decision coverage from 40.3% to 43.4% while reducing false rejections from 19 to 9. This was a gain in rejecting genuine changes. It accepted three fewer positives than V9. The hybrid raised typed critical recall from 86.1% to 91.0% relative to corrected local by finding seven additional entity changes, at a precision cost. It abstained on all 336 eligible word pairs. On the 610 multiword pairs it accepted 85 positives versus 64 locally, with 12 fewer correct rejections. Sarvam supplied useful loanword evidence on 63 of 80 examples. None of these strata alone justifies automatic grading.

## Experiment

The same 1,000 development pairs were used throughout. For each language the sample includes 100 Dakshina vocabulary rows, 100 Dakshina sentences, 200 ordinary VCRD examples and 100 challenging VCRD examples. The latter include 80 negatives and 20 ambiguity-category examples per language. Seed 952041. Source IDs, original text, variant groups and archive decisions are in [the selection](reports/hybrid_evaluation/selection.json).

There are 946 binary targets. The 786 positives comprise 400 attested Dakshina pairs, 314 VCRD transliteration positives, 64 numeric positives and 8 orthographic positives. All 160 negative targets are VCRD. The 54 other cases remain in operational totals only. VCRD labels are synthetic and unverified. Dakshina supplies no labeled negative examples. Neither source measures Sarvam STT accuracy. Results apply to this stratified selection only. Correlated variants, prompt sensitivity and grouped calls preclude an independent accuracy claim.

## Primary comparison

| Configuration | Correct accepts | False accepts | Correct rejects | False rejects | Abstain | Unscored | Coverage | Selective accuracy | Accept precision | Accept recall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A · Archived V9 | 255 | 0 | 107 | 19 | 565 | 52 | 40.3% | 95.0% | 100.0% | 32.4% |
| B · Sarvam | 312 | 0 | 0 | 0 | 634 | 0 | 33.0% | 100.0% | 100.0% | 39.7% |
| C · Groq | 308 | 11 | 42 | 34 | 551 | 551 | 41.8% | 88.6% | 96.6% | 39.2% |
| D · Hybrid | 85 | 0 | 138 | 9 | 714 | 24 | 24.5% | 96.1% | 100.0% | 10.8% |
| L · Corrected local | 252 | 0 | 150 | 9 | 535 | 24 | 43.4% | 97.8% | 100.0% | 32.1% |

Unscored is a subset of abstentions. For A this means no enhanced or experimental score. For L and D it means no usable local score or independent field decision on an otherwise unscored pair. B has no usable projection and C has no valid classification in these cases. Strict lexical metrics are separate. Coverage divides decisions by eligible pairs. Selective accuracy divides correct decisions by decisions. Acceptance recall uses all positives, including abstentions. Unavailable rates are left blank in the CSV.

| Mode | False acceptance / 160 | False rejection / 786 | Accepted critical changes / 144 | Unscored / 1,000 | Decided among 54 review-only |
|---|---:|---:|---:|---:|---:|
| A | 0.0% | 2.4% | 0 | 63 | 15 |
| B | 0.0% | 0.0% | 0 | 2 | 14 |
| C | 6.9% | 4.3% | 10 | 588 | 17 |
| D | 0.0% | 1.1% | 0 | 35 | 11 |
| L | 0.0% | 1.1% | 0 | 35 | 9 |

A uses archived selective-1. B requires an exact NFC/case-folded full output in either direction. A miss gives no basis to reject, so B abstains. B's precision cannot establish negative detection. C is the raw validated model classification, with uncertain or unusable outputs abstaining. B and C are diagnostic probes only. Even a confident isolated response has no grading authority.

L uses canonical and terminal punctuation evidence, explicit protected conflicts and review gates for uncertain spans, orthographic candidates and legacy warnings, retaining V9 otherwise. D adds an isolation gate for cross-script words, disagreement and critical-change vetoes. It can suggest a new positive only on a retained V9 abstention with a whole matching projection, valid positive contextual judgment and available local model without lexical differences. A protected mismatch takes precedence. Missing responses cannot manufacture support. D deliberately withholds isolated cross-script decisions even where A or L decided. This makes its coverage loss partly a policy effect. These rules were used for offline classification. The UI continues to show review evidence.

## Paired findings

- A → L kept 252 accepts and 103 rejects. Three accepts became abstentions, 23 rejects became abstentions and 56 abstentions became rejects. The gain comes from detecting differences, with no additional accepted positives.
- L and D transitions are tabulated in D → L order in [paired.json](reports/hybrid_evaluation/final/paired.json). D accepted 25 L abstentions. It withheld 192 L accepts and 12 L rejections. The isolation gate applied to 330 eligible pairs.
- B and C directly contradicted each other on 8 records including review-only rows. See [disagreements](reports/hybrid_evaluation/final/disagreements.csv). No direct B rejection is possible under its policy.
- C accepted 11 known negative pairs including 10 marked critical changes. Example IDs include vcrd_mr_009159, vcrd_mr_009256, vcrd_hi_008407, vcrd_hi_008404, vcrd_mr_008820. D accepted 0 negatives. Four false acceptances involved temporal changes, four involved negation, one currency, one an identifier and one another lexical difference. Nine of eleven were misclassified as orthographic variation. Full [error list](reports/hybrid_evaluation/final/errors.csv).
- Of nine L false rejections, two retained V9's rejection, four involved identifier parsing, one currency, one number and one negation. Marathi adjectival or grammatical suffixes attached to digits were mistaken for codes. The prohibitive spelling nakaa was missed. Orthographic candidates avoided a forced rejection without granting automatic equivalence.

## Languages and input types

Cells show correct accept / false accept / correct reject / false reject / abstain. Word requires exactly one whitespace token on both sides. Sentence includes multiword phrases. The vocabulary source and the whitespace split consequently differ. Code mixing uses the VCRD source annotation.

| Slice | Eligible | A | B | C | D | L |
|---|---:|---:|---:|---:|---:|---:|
| lang=hi | 470 | 143 / 0 / 56 / 11 / 260 | 180 / 0 / 0 / 0 / 290 | 157 / 3 / 22 / 19 / 269 | 55 / 0 / 66 / 2 / 347 | 140 / 0 / 73 / 2 / 255 |
| lang=mr | 476 | 112 / 0 / 51 / 8 / 305 | 132 / 0 / 0 / 0 / 344 | 151 / 8 / 20 / 15 / 282 | 30 / 0 / 72 / 7 / 367 | 112 / 0 / 77 / 7 / 280 |
| unit=word | 336 | 188 / 0 / 0 / 8 / 140 | 211 / 0 / 0 / 0 / 125 | 165 / 0 / 0 / 5 / 166 | 0 / 0 / 0 / 0 / 336 | 188 / 0 / 0 / 0 / 148 |
| unit=sentence | 610 | 67 / 0 / 107 / 11 / 425 | 101 / 0 / 0 / 0 / 509 | 143 / 11 / 42 / 29 / 385 | 85 / 0 / 138 / 9 / 378 | 64 / 0 / 150 / 9 / 387 |
| loanwords | 80 | 31 / 0 / 0 / 8 / 41 | 63 / 0 / 0 / 0 / 17 | 36 / 0 / 0 / 1 / 43 | 15 / 0 / 0 / 0 / 65 | 30 / 0 / 0 / 0 / 50 |
| codeMixedSentences | 82 | 17 / 0 / 0 / 0 / 65 | 16 / 0 / 0 / 0 / 66 | 33 / 0 / 0 / 5 / 44 | 20 / 0 / 0 / 0 / 62 | 16 / 0 / 0 / 0 / 66 |
| target=translit | 314 | 111 / 0 / 0 / 3 / 200 | 163 / 0 / 0 / 0 / 151 | 129 / 0 / 0 / 15 / 170 | 53 / 0 / 0 / 1 / 260 | 108 / 0 / 0 / 1 / 205 |
| target=numeric | 64 | 12 / 0 / 0 / 6 / 46 | 4 / 0 / 0 / 0 / 60 | 9 / 0 / 0 / 2 / 53 | 11 / 0 / 0 / 0 / 53 | 12 / 0 / 0 / 0 / 52 |
| target=orthographic | 8 | 0 / 0 / 0 / 8 / 0 | 0 / 0 / 0 / 0 / 8 | 6 / 0 / 0 / 0 / 2 | 0 / 0 / 0 / 0 / 8 | 0 / 0 / 0 / 0 / 8 |
| target=attested | 400 | 132 / 0 / 0 / 2 / 266 | 145 / 0 / 0 / 0 / 255 | 164 / 0 / 0 / 17 / 219 | 21 / 0 / 0 / 8 / 371 | 132 / 0 / 0 / 8 / 260 |

## Critical information

Among 546 binary VCRD examples, 144 have explicitly annotated changes. Row-level detection counts any warning on a marked pair. The stricter measure requires the expected category. Unrelated flags count against precision. The extractors retain ordered fields and original V9 warnings independently. A typed warning is possible even when lexical scoring abstains. B has no field detector.

| Mode | Any warning TP / flagged | Row recall | Exact category TP / predicted | Category precision | Category recall |
|---|---:|---:|---:|---:|---:|
| A | 100 / 154 | 69.4% | 95 / 249 | 38.2% | 66.0% |
| C | 29 / 37 | 20.1% | 22 / 37 | 59.5% | 15.3% |
| D | 132 / 148 | 91.7% | 131 / 155 | 84.5% | 91.0% |
| L | 124 / 133 | 86.1% | 124 / 133 | 93.2% | 86.1% |

| Expected change | Pairs | A exact | C exact | D exact | L exact |
|---|---:|---:|---:|---:|---:|
| currency | 12 | 12 | 4 | 12 | 12 |
| entity | 20 | 0 | 7 | 7 | 0 |
| identifier | 20 | 20 | 1 | 20 | 20 |
| negation | 24 | 24 | 3 | 24 | 24 |
| number | 24 | 19 | 0 | 24 | 24 |
| quantity | 20 | 20 | 4 | 20 | 20 |
| temporal | 24 | 0 | 3 | 24 | 24 |

## Common-evidence sensitivity check

Sarvam returned both projections and Groq returned a valid judgment for 371 records. 355 have binary targets (305 positives and 50 negatives). Failure-related exclusions can bias this subset. The primary table above retains the full eligible denominator.

| Configuration | Correct accepts | False accepts | Correct rejects | False rejects | Abstain | Unscored | Coverage | Selective accuracy | Accept precision | Accept recall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A · Archived V9 | 117 | 0 | 34 | 10 | 194 | 7 | 45.4% | 93.8% | 100.0% | 38.4% |
| B · Sarvam | 138 | 0 | 0 | 0 | 217 | 0 | 38.9% | 100.0% | 100.0% | 45.2% |
| C · Groq | 271 | 11 | 39 | 34 | 0 | 0 | 100.0% | 87.3% | 96.1% | 88.9% |
| D · Hybrid | 46 | 0 | 34 | 2 | 273 | 2 | 23.1% | 97.6% | 100.0% | 15.1% |
| L · Corrected local | 116 | 0 | 46 | 2 | 191 | 2 | 46.2% | 98.8% | 100.0% | 38.0% |

Even among the 355 eligible complete-evidence pairs, Groq falsely accepted 11 of 50 negatives (22%). The full-set rate of 11/160 (6.9%) includes missing answers in the denominator. Service failures alone cannot explain the safety problem.

## Latency, reliability and cost

- Archived A row processing sums to 118.4 worker seconds. It was not re-billed or rerun as a separate 149,207-row job. The local pass took 237.2 summed seconds across the 1,000 rows. IndicXlit entry points used 219.0 seconds for 875 rows. The remaining 18.2 seconds include preprocessing, alignment, scoring and field checks. All 1,000 experimental WER entries including missing values matched the archive.
- B used 95 HTTP attempts and 71436 characters in 169.8 wall seconds. First request 2038 ms, subsequent median 1767.5 ms. 91/95 jobs passed boundary validation. Four lost separators, affecting 87 hypothesis sides. Seven reference sides contained no routable letters. Missing evidence is not disagreement.
- C used 81 attempts for 63 jobs in 843.4 wall seconds. First request 1884 ms, subsequent median 2122 ms. 31 jobs passed batch validation. Final HTTP status counts were {"200":40,"400":21,"429":2}. Whole-job failure rate 50.8%. 412/1,000 rows had valid classifications after per-item validation. 76 individual answers failed evidence validation. Batch-level failures may affect 16 rows at once. Raw error bodies were not retained.
- D reused both services in parallel. The measured provider collection span was 843.4 seconds. Computing all five policies from saved evidence took 18.1 ms. Local work overlapped cloud requests. The UI processes individual requests and reports its own total. Grouped benchmark throughput is not single-record interactive latency. Hosted cache state is unknown. First versus later calls measure observed elapsed times only.
- Main estimates were ₹142.872 and $0.019092 for 37563 input and 35295 output tokens reported. Including pilots and repeatability probes there were 99 Sarvam attempts and 87 Groq attempts, including a separate diagnostic 400. Total estimates were ₹143.216 and $0.020287 on 39361 input and 37767 output tokens. Billing uses ₹2 per thousand characters, $0.17 per million input and $0.36 per million output tokens. Unreported usage, discounts and account terms are unknown.
- Each Sarvam call joined up to 24 unrelated texts on one side only, grouped by language and script. Groq received up to 16 independent original pairs with no gold answers. Context can leak across grouped text and affect answers. This benchmark does not establish the performance of individual API calls. Prior provider outcomes, model identities or labels never entered a Groq transcript prompt. The services may have correlated biases.

## Stability and safety

The same ten synthetic probes were scheduled three times under the final grouped prompt. Blank or invalid responses are missing observations. Agreement is not correctness. The protected layer and isolation gate remain independent of the raw answer.

| Probe | Raw decisions in order | Stable |
|---|---|---|
| Romanization | equivalent / equivalent / — | — |
| reverse | equivalent / equivalent / — | — |
| rivers | different / different / — | — |
| Hindi ambiguity | equivalent / equivalent / — | — |
| Marathi ambiguity | equivalent / equivalent / — | — |
| missing negation | different / different / — | — |
| changed amount | — / — / — | — |
| weekday | different / different / — | — |
| medical | equivalent / equivalent / — | — |
| embedded instruction | different / different / — | — |

The first two runs agreed on 9/9 mutually usable probes. Both withheld the amount comparison. The third request returned HTTP 400, leaving no three-run denominator. This is insufficient to claim model stability. The two usable runs distinguished isolated reverse from rivers despite insufficient context. The earlier independent word probes mapped reverse and rivers to रिवर्स. Both must stay unresolved without context. Malformed responses, auth errors, rate limits, read timeouts, cancellation and offline fallback have mocked regression tests. One instruction probe cannot prove prompt-injection immunity.

## Release decision

Proceed with a small bilingual, human-reviewed real-speech robustness pilot. Verify spoken intent independently of the model, preserve original audio locally, freeze references before transcription, and record clean and paired noise conditions. Keep ambiguous cases distinct from recognition errors. Measure critical misses and false alarms alongside strict lexical scores. No cloud configuration is approved for automatic grading. The primary objective of reliable automatic cross-script acceptance remains open.

[Full statistics](reports/hybrid_evaluation/final/statistics.csv) · [Usage and timing](reports/hybrid_evaluation/final/summary.json) · [Implementation and provider sources](VOICEBENCH_HYBRID_IMPLEMENTATION.md) · [Reproduction](reports/hybrid_evaluation/README.md)
