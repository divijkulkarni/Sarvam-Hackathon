# From a transcript score to a reviewable speech benchmark

[Home](../README.md) · [Issue history](ISSUE_HISTORY.md) · [Decisions](ENGINEERING_DECISIONS.md) · [Benchmark evidence](BENCHMARK_RESULTS.md) · [Limits](KNOWN_LIMITATIONS.md)

The first successful demonstration produced an attractive number. On a familiar ticket request, enhanced WER fell to zero. A different request then exposed a vocabulary dependency. That contrast explains why the released product keeps a literal score, a separate review of protected information and an explicit way to leave a comparison unresolved.

## Reading the chronology

The owner’s *Complete Project Handover* and *Complete Development and Issue Timeline* describe the project **before V8 implementation**. The latter numbers 21 phases from 0 to 20. Those numbers are retained below. Private source documents and recordings are excluded. Later entries use implementation logs, fixtures, audit dispositions, release manifests and saved report measurements. The [issue register](ISSUE_HISTORY.md) gives the failure, attempted fix, decision and evidence for each case.

The owner dates initialization to **December 23, 2026** and the V8 handoff to **December 26**. All 15 locally available Git commits have **December 24** author dates, including the V7 checkpoint. The handoff date cannot establish when that commit was made. Version order below follows the evidence without assigning missing dates. Git abbreviations identify actual local objects. The later releases were working-tree snapshots, with no verified V8, V9 or freeze commit.

## December 23–24 and the original phases

| Phase | Work, failure and consequence | Checkpoint or evidence |
| --- | --- | --- |
| 0 · Dec 23 | Establish local credentials and prove an STT request can return text. This tested connectivity only. | Owner chronology, initial integration d1e9d78 |
| 1 · Dec 23–24 | Build the conventional word and character edit workflow. Romanized references could approach 100% WER against Devanagari. Variable-length numbers also shifted raw token displays. | Platform 235d371, dataset label guard d4ce4d4, issues 001–005 |
| 2 · V1 | Add multilingual normalization and protected checks. Keep strict scoring available while checking profiles and exports. | 6b5e6a2, 505d0e0, V1 checkpoint 8d9d74c |
| 3 · V2 | Canonicalize INR across scripts. A spoken rupee alias still left 9.52% enhanced WER in the observed example. | 32a47f1, issue 006 |
| 4 · V3 | Cover the rupee alias. The repeated case reached 21 matched canonical words, yet an unfamiliar flight request lost the enhanced result. Inspection found vocabulary overlap. | 997f086, issues 007–008 |
| 5 · Feasibility | Evaluate open vocabulary on a CPU laptop. Fairseq resolution failed on the Python 3.14 wheel path. A pinned INT8 ONNX export ran both ways, with weaker exact reverse spelling. | Local feasibility report, issues 009–012 |
| 6 · V4 | Separate Unicode scoring from IndicXlit suggestions. Leave validated cross-script scores unavailable when evidence is insufficient. Positional highlights still needed repair. | 8af78cb, issues 013–015 |
| 7 · V5 | Attempt a replacement alignment and broader sound matching. Patch context failed, parallel alignment paths remained and phonetic folding risked losing distinctions. Reject that build as a baseline. | Patch review, issues 016–019 |
| 8 · V6 | Consolidate canonical alignment with original offsets. Whitespace-tolerant patching exposed duplicate JSX and TS1381. A stale build passed 17/20 browser cases. Rebuild before trusting the 20/20 rerun. | 49e8fdd, issues 020–022 |
| 9 · V6 Live | Explicit Hindi improved the experimental rate from 28.6% to about 19%. Audio routing helped the output more than the reference. Spellings still diverged. | Issues 023–024 |
| 10 · V7 attempts | Incomplete development-agent runs delayed delivery. Retain progress notes and verify actual files after handoff. | Issues 025–026, workflow failures |
| 11 · V7 initial | Share routing evidence and project each side separately. Two ticket occurrences and budget remained unresolved on the familiar input. | [V7 progress](../VOICEBENCH_V7_PROGRESS.md), intermediate 407 checks |
| 12 · V7 refinement | Guard spelling proposals and retain uncertainty. The familiar case reached zero experimental WER, while small Bengali and Marathi probes still had errors. | Issues 027–029 |
| 13 · External rerun | 384 ordinary backend passes but only 12/20 model checks succeeded without all local artifacts. Browser tests were not repeated externally. | Handover, issues 030–031 |
| 14 · Technical | A protected negative and an informal final vowel accounted for two experimental edits. Test both as separate components. | Issues 032–033 |
| 15 · Medical | Distinguish loanword and weekday spelling from omissions and a possible procedure change. No supplied critical vocabulary covered the latter. | Issues 034–037, audio attribution unverified |
| 16 · Financial | Reverse spelling differed despite plausible forward transliteration. Exact agreement could sacrifice recall. | Issue 038 |
| 17 · Combined | Deduplicate the repeated financial input. Eight experimental edits over 41 words contrasted with three owner-assessed edits. The owner assessment is provisional. | [V8 progress](../VOICEBENCH_V8_PROGRESS.md), issues 039–040 |
| 18 · Testing strategy | Reduce repeated recording by separating authored text tests, synthetic round trips and independent speech. Only the first two could be automated here. | Issues 041–043 |
| 19 · Handoff | Checkpoint V7 at 8be1226. The originally untracked progress file appears in 71b9ac5. The timeline places creation of the V8 branch here. | Issues 044–045, local Git log |
| 20 · V8 objectives | Request contextual handling, uncertainty and reproducible validation. These were objectives at handoff. | Compare the implementation evidence below |

## From V8 to the December 26 freeze

| Milestone | Discovery and decision | Verification and remaining boundary |
| --- | --- | --- |
| V8 | Scoped negators and model-backed final vowels helped specific failures. Add partitioned text fixtures and a separately authorized synthetic loop. | [V8 validation](../VOICEBENCH_V8_VALIDATION.md), held-out gains concentrated on negation. |
| V8.1 | A leading fraction could lose punctuation and negator counts missed class changes. Preserve signs, distinguish units, score specified targets only. | [V8 progress](../VOICEBENCH_V8_PROGRESS.md), 15 added tests. One normalized ID tokenization changed. Strict scores remained stable in replay. |
| V9 | A mixed-script unit conflict could yield experimental zero. Withhold conflicting zeroes, preserve uncertainty and add local annotation and selective metrics. Fix a timing-sensitive mock and strengthen file-import privacy. | [V9 validation](../VOICEBENCH_V9_VALIDATION.md), 52 prior rows stable apart from timing. New eight-case probe lacks independent labels. |
| Cross-script investigation | A correct possible reading could be below rank one or absent. Inspect forward, reverse and competing candidates, while keeping edit decisions frozen. | 68 focused probes. Six of ten loanwords remained unresolved. See [decisions](ENGINEERING_DECISIONS.md). |
| Dataset baseline | Author 10,000 VCRD pairs. Combine eligible development and regression data with Dakshina words and sentences. Measure withholding separately. | [149,207 text pairs](BENCHMARK_RESULTS.md). Exclude the VCRD reserve and disclose overlaps. |
| Hybrid evaluation | Test Sarvam text projection and Groq review separately and together. Boundary loss, collisions and missing responses limit coverage. Retain corrected local as default. | [Five policies](BENCHMARK_RESULTS.md), same 1,000 development examples. |
| Audit and remediation | A tracked-only import failed. Shared protected fields, history access checks, damaged-row recovery, retry accounting and portable PCM tests address confirmed failures. | F01–F23 map to issues 061–083. Clean bundle passed. Publication and independent speech work remain separate. |
| Linguistic and metrics review | Add constrained Marathi suffix groups, guarded Roman spelling and separate reference coverage. Preserve older method IDs and strict scoring. | Twenty saved exports, 23 scored rows in the linguistic comparison. A saved report is a regression input, not a new recording. |
| Independent review | A longer minimal pair defeated a length threshold. Preserve vowel uncertainty, decimal prefixes and written-precision warnings. | F-IA1–3, issues 093–095. Reduced proposal recall was accepted. |
| Backend freeze | A missing Hindi command variant triggered false warnings. Restrict correction to the command vocabulary and keep dropped negation detectable. | Six new cases, seven invariant rows, 132-file archive. |
| UI freeze | Simplify the speech workflow, show extra output separately and retain contextual explanations alongside literal edits. Fix print and amount labels. | 27 exports represented 26 runs and 34 conditions. 133-file archive, all 50 backend files identical to backend freeze. |
| Dec 26 · Final Live evidence | Inspect four completed exports covering ten rows. Translation remained unscored. No threshold crossing was observed in the Hindi sweep. | [Final observations](BENCHMARK_RESULTS.md). No new calls, general robustness claim or independent adjudication. |

The [decision record](ENGINEERING_DECISIONS.md) explains why seemingly better benchmark numbers did not automatically become scoring rules. The [limitations](KNOWN_LIMITATIONS.md) describe what would require new evidence.
