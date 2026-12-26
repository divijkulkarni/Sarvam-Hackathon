# Benchmark results and evidence boundaries

[Home](../README.md) · [Timeline](DEVELOPMENT_JOURNEY.md) · [Issues](ISSUE_HISTORY.md) · [Decisions](ENGINEERING_DECISIONS.md) · [Limits](KNOWN_LIMITATIONS.md)

Software passes, text-pair decisions and provider measurements answer different questions. All results below come from preserved records. No new speech inference, paid calls or dataset reruns were performed during submission preparation.

## Test progression

Each block represents roughly 50 passing checks, with the exact total alongside it. Suites changed over time. The real-model column contains separately invoked integration tests. The ordinary base rerun overlaps the backend suite and is never added.

```text
Milestone       Backend + Model + Web    Passes
V1                 206      —      18     224  ████
V2                 277      —      19     296  ██████
V4                 354      2      20     376  ████████
V6                 366      2      20     388  ████████
V7                 384     20      20     424  ████████
V8                 407     20      21     448  █████████
V8.1               422     20      21     463  █████████
V9                 471     20      23     514  ██████████
Hybrid             547     31      27     605  ████████████
Remediation        682     35      29     746  ███████████████
Linguistic         731     35      31     797  ████████████████
Independent        748     35      32     815  ████████████████
Backend freeze     754     35      32     821  ████████████████
UI freeze          754     35      38     827  █████████████████
```

- **Historical counts** through V6 are arithmetically checked against the owner’s chronology. Both handover documents report 376 and 388. Early browser labels do not establish a particular browser build. Original raw logs were unavailable for independent verification. Dashes indicate no separate count.
- **Recorded suite comparisons** come from [V7 progress](../VOICEBENCH_V7_PROGRESS.md), [V8 validation](../VOICEBENCH_V8_VALIDATION.md), [V9 validation including V8.1](../VOICEBENCH_V9_VALIDATION.md) and [hybrid progress](../VOICEBENCH_HYBRID_PROGRESS.md). The rejected V5 attempt and intermediate reruns are excluded.
- **Later results** come from the final remediation, linguistic and independent review reports and freeze logs. The final base run passed 666 and skipped 88 optional cases. The installed-model backend covered those cases. Six additional browser checks distinguish the last two freezes. A software pass does not establish speech accuracy.

## What the early probes showed

V7’s familiar example reached zero experimental WER. The owner’s three different examples yielded 2/14 technical, 5/14 medical and 1/13 financial edits. After deduplication, 8/41 = **19.51%**. The owner estimated 3/41 = **7.32%**. This gap motivated investigation. The manual figure lacks independent adjudication.

In the 52-row V8 comparison, acceptance on 13 previously held-out positives increased from 9 to 12. Of 16 negatives, 13 were rejected and three withheld. Expected flag inclusion rose from 5/8 to 8/8. The gains concentrated on negation. After inspection the split can no longer serve as a fresh blind test. V9 reproduced all 52 non-timing rows from V8.1. Its separate eight-case probe had seven authored answers and one pending item. The V8 synthetic Hindi pilot returned zero edits in four words across a single generated clip. A TTS round trip cannot estimate performance across human speakers.

## Frozen baseline · 149,207 text pairs

Source records are the local baseline report, preprocessing notes and batch digests. VCRD 1.0 contains 10,000 synthetic pairs by Divij Kulkarni, 5,000 per language according to the manifest. The authoring process supplied the labels including 1,500 negatives. None was independently adjudicated. The separate 1,500-row reserve was excluded. Files were checked against stored digests. This measures the evaluator without audio.

| Cohort | Hindi | Marathi | Combined |
| --- | ---: | ---: | ---: |
| VCRD development | — | — | 7,000 |
| VCRD regression | — | — | 1,500 |
| Dakshina lexicon train | 44,204 | 56,303 | 100,507 |
| Dakshina lexicon development | 4,358 | 5,658 | 10,016 |
| Dakshina lexicon test | 4,502 | 5,682 | 10,184 |
| Dakshina sentences development | 5,000 | 5,000 | 10,000 |
| Dakshina sentences test | 5,000 | 5,000 | 10,000 |
| **Total** | | | **149,207** |

Dashes indicate pooled VCRD counts. The total is 8,500 VCRD + 120,707 lexicon + 20,000 sentence pairs. The audit flagged nine development fixture overlaps and 40 Hindi and 29 Marathi sentence overlaps. Historical denominators are retained. The [Dakshina dataset](https://github.com/google-research-datasets/dakshina) supplies attested spellings without a matched negative class. Training-split records here are inputs to evaluation only.

In VCRD regression, **381/1,138** transliteration positives were accepted, four rejected and 753 withheld. Of 150 negative examples, zero were accepted, 78 rejected and 72 withheld. A low false-accept count can coexist with poor decision coverage.

## Five-policy comparison

The [controlled comparison](../VOICEBENCH_HYBRID_BENCHMARK.md) used seed 952041. Each language contributed 100 Dakshina words, 100 sentences, 200 ordinary and 100 challenging VCRD cases. Of 1,000 development pairs, 946 had binary targets (786 positive, 160 negative). The other 54 contribute only to operational totals. All negative targets came from VCRD.

| Policy | Correct accept | False accept | Correct reject | False reject | Abstain | Coverage | Selective accuracy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Archived V9 | 255 | 0 | 107 | 19 | 565 | 40.3% | 95.0% |
| Sarvam projection | 312 | 0 | 0 | 0 | 634 | 33.0% | 100.0% |
| Groq review | 308 | 11 | 42 | 34 | 551 | 41.8% | 88.6% |
| Hybrid | 85 | 0 | 138 | 9 | 714 | 24.5% | 96.1% |
| Corrected local | 252 | 0 | 150 | 9 | 535 | 43.4% | 97.8% |

Coverage = decisions / 946. Selective accuracy = correct decisions / decisions. Unscored rows are a subset of abstentions. The Sarvam-only policy made no negative decisions. Its 100% applies to 312 decisions. Corrected local made 411 decisions with 402 correct against the available labels. It accepted three fewer positives than archived V9 but correctly rejected 43 more negatives.

Hybrid found seven additional typed changes, lifting measured critical recall from 86.1% to 91.0% with a precision cost. It withheld all 336 eligible isolated-word pairs. Separate operator costs and reliability are discussed in [Engineering decisions](ENGINEERING_DECISIONS.md). These figures describe the archived policies. Later field and surface rules were not benchmarked again on the full population.

## Final Live observations · December 26, 2026

Four completed Saaras v4 exports were read locally. The times are UTC from export creation metadata, rounded to minutes. No transcript or recording is reproduced. Each rate below is a WER percentage from the corresponding saved field.

| UTC | Mode and language | Conditions | Strict | Normalized | Enhanced | Experimental grouped |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 12:14 | Hindi native transcription | Clean | 18.18% | 18.18% | 0% | Unavailable |
| 12:17 | Marathi-English codemix | Clean | 16.67% | 0% | 8.33% | 0% |
| 12:20 | Marathi audio to English | Clean | Unscored | Unscored | Unscored | Unscored |
| 12:23 | Hindi transcription, pink noise sweep | Clean, 30, 20, 15, 10, 5 and 0 dB | 18.18% each | 18.18% each | 0% each | Unavailable |

**No breaking point was observed** at the configured 25% WER limit in the final sweep. Seven conditions on one clip share a speaker and utterance. Equal rates do not establish equal transcripts or general noise robustness. Translation completed without a reference. Quality remains unverified.

Strict scores compare original lexical forms. Normalized scores use configured text rules. Enhanced uses available canonical representations. Experimental grouped WER can combine multiple reference words or withhold a score. A zero on one path cannot overwrite another path. Projected CER and experimental cross-script estimates are distinct from literal code-point CER. See the [measurement protocol](methodology.md).
