# VoiceBench AI V8 validation

**Decision** — suitable for local experimental review. Do not promote cross-script estimates to validated metrics. V8 improves the small held-out set on negators only. No general loanword or clinical accuracy claim follows.

## Frozen text comparison

[Fixtures](docs/v8-fixtures.json) · [V7 baseline](docs/v8-baseline.json) · [V8 results](docs/v8-results.json). Both runs used the installed pinned model. Group keys include partition, category, language and profile. The held-out split was inspected after scoring changes. It is authored synthetic material, not independent bilingual adjudication. There are five owner-observed token pairs, no complete recordings of the three owner runs, and no new external dataset. See the [earlier external pilot and release gate](docs/xlit-gate.md) for additional evidence requirements. These cases cannot reproduce or revise the owner's combined 41-token score.

| Measure | Development V7 | Development V8 | Held-out V7 | Held-out V8 |
|---|---:|---:|---:|---:|
| Cases | 22 | 22 | 30 | 30 |
| Equivalent pairs accepted | 0/9 | 5/9 | 9/13 | 12/13 |
| False substitutions per equivalent reference word | 9/13 | 4/13 | 4/20 | 1/20 |
| Negative pairs rejected | 11/12 | 11/12 | 13/16 | 13/16 |
| Negative pairs falsely accepted | 0/12 | 0/12 | 0/16 | 0/16 |
| Exact target edit count on negatives | 11/12 | 11/12 | 13/16 | 13/16 |
| Expected protected flags found | 4/6 | 6/6 | 5/8 | 8/8 |
| Unresolved substitutions per scored reference word | 13/32 | 8/32 | 8/41 | 5/41 |
| Mean absolute WER deviation from authored target | 38.33 pp | 16.67 pp | 9.62 pp | 1.92 pp |
| Unscored | 1 | 1 | 3 | 3 |

Each split has one unsupported review case excluded from positive and negative labels. Deviation uses 20 and 26 scored labeled pairs. Flag coverage checks inclusion, not precision. Exact error counts alone cannot prove correct localization. Three held-out negatives involving date, identifier and phone abstained from enhanced scoring and triggered review. Development time also abstained. No observed false equivalence among scored negatives is weak evidence at this scale.

Held-out improvements are v8-23 through v8-25 in Hindi and Marathi. Hindi code-mix v8-38 remains one unresolved edit out of two despite zero projected CER. Development v8-20 remains one of three. Bengali, Kannada, Malayalam and Telugu had same-script equivalents. Tamil and Punjabi had same-script negatives. Gujarati included a loanword. English includes structured negatives and a marked phrase. Urdu was unsupported for cross-script modeling. These tiny categories are not language certifications.

| Owner development pair | V7 → V8 estimated WER | V7 → V8 projected CER |
|---|---:|---:|
| nahi / नहीं | 100% → 0% | 75% → 0% |
| padega / पड़ेगा | 100% → 0% | 16.67% → 0% |
| cholesterol / कोलेस्ट्रॉल | 100% → 100% | 36.36% → 36.36% |
| Monday / मंडे | 100% → 100% | 33.33% → 33.33% |
| reverse / रिवर्स | 100% → 100% | 14.29% → 14.29% |

The first two had protected projection disagreement and final vowel duplication. The last three lacked sufficient independent agreement. For example, reverse appears among several candidates including rivers. Selecting a beam item because the opposite text contains it would bias scoring. The existing ticket test retained zero experimental word edits and 2/112 projected character edits.

## Synthetic and performance evidence

[One-case plan](docs/v8-dry.json) · [live metadata](docs/v8-live.json) · [five-case dry plan](docs/v8-plan.json). A single Hindi finance/negation reference went through synthesis and recognition. Both HTTP 200, 0.903 s TTS, 0.557 s STT, 1.84 s generated audio, 15.44 ms evaluation. Zero edits out of four words. Two requests, no retries or cache hits. Estimated ₹0.036 synthesis + ₹0.01503 recognition, ₹0.50 run limit. Actual debit and balance unknown. The five-case multilingual plan estimated 10 requests and ₹1.401, none sent. No real multilingual voice coverage claim. Spoken content was not independently checked. Cached resume was tested with mocked HTTP, two hits and zero repeat requests.

Windows Python 3.14.7 CPU, existing model cache. In a fresh interpreter after imports, eleven evaluations of v8-2 took 989.87 ms on first use and 43.41 ms warm median over the other ten. Peak process working set 151.02 MiB via GetProcessMemoryInfo. Total evaluation timings from row ms were 2308.49 ms V7 and 1810.88 ms V8 for 52 cases, about 22.53 and 28.72 cases/s excluding CLI startup and I/O. Single passes with different system cache conditions cannot establish a speedup.

## Regression and security

| Check | Baseline | Final |
|---|---:|---:|
| Backend pytest | 384 | 407 |
| Real IndicXlit | 20 | 20 |
| Edge Playwright | 20 | 21 |
| Total passed | 424 | 448 |

No skipped tests counted. First browser rerun had two ambiguous JSON picker failures, resolved by distinguishing the validation input. Full suite passed after the correction. Only policy-version expectations changed in existing tests. No paid calls in ordinary tests. Ruff lint and formatting, pip check, Prettier, TypeScript, Vite and copy-notices passed. Starlette test-client deprecation and Lucide bundler directives remain warnings. Pinned requirements audit and npm audit found no known vulnerabilities. Bandit returned 343 low findings including test assertions and existing subprocess and pseudorandom uses, no medium or high findings. These checks do not prove the absence of security defects.

[Implementation and exact commands](VOICEBENCH_V8_IMPLEMENTATION_REPORT.md)

Gitleaks redacted stdin scan of tracked and nonignored untracked content returned 0 across 94 files. Git diff whitespace check passed. The private .env, sample.wav and virtual environment remain ignored.
