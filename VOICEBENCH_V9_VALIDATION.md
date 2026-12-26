# VoiceBench AI V9 validation

**Release decision** — ready for local engineering review. Independent human, real-speech and production validation remain blocked. This is an offline, policy-level assessment. [Implementation and live controls](VOICEBENCH_V9_IMPLEMENTATION_REPORT.md) · [commands and rerun log](VOICEBENCH_V9_PROGRESS.md).

## Verification

| Suite | Recovered V8.1 | Final V9 | Final failures / skips |
|---|---:|---:|---:|
| Pytest including contracts, API mocks, scoring and dataset validation | 422 | 471 | 0 / 0 |
| Explicit real IndicXlit integration | 20 | 20 | 0 / 0 |
| Playwright on Microsoft Edge | 21 | 23 | 0 / 0 |
| Ruff lint and format, pip check, Prettier, TypeScript/Vite and postbuild | pass | pass | checks without case counts |

The 49 new backend cases include seeded normalization and edit invariants, WER over 100%, empty and long inputs, malformed text, missing models, span boundaries, grouping, quantities, polarity, duplicate IDs, cross-partition leakage, optional labels, undefined metrics, report compatibility and mocked pilot failure. Browser additions exercise schema 2 and nonpersonal access. The explicit integration suite ran with the local model. No dependency or model blocker. One intermediate full run failed an in-flight job test under load. Event synchronization fixed the mock race without changing production job handling. See progress log. Warnings include Starlette's deprecated httpx TestClient integration, lucide-react use-client bundling directives, Node color settings and Git line-ending conversion. There is no separate npm typecheck script.

## Frozen schema 1 replay

All 52 case rows matched the fresh V8.1 run and the previous session's archived V8.1 JSON on every non-timing row field. Metadata records the new policy. This historical split was inspected previously. No targets were edited. The three named development loanwords retain one unresolved substitution apiece.

| Partition | Accepted equivalents | Rejected negatives | False accepts among negatives | Unscored | Expected flag sets |
|---|---:|---:|---:|---:|---:|
| Development | 5/9 | 11/12 | 0/12 | 1/22 | 6/6 |
| Previously held out | 12/13 | 13/16 | 0/16 | 3/30 | 8/8 |

Each split includes one review-only case. Three held-out negatives abstained. No gain in measured frozen acceptance is claimed. Preserving rates here does not establish generalization. The historical schema 1 rule and schema 2 selective decisions use different definitions.

## New schema 2 regression probe

Version development-1 · selective-1 · multilingual-9 · v9-context-1. SHA-256 `753ce423571d7caf5ef2eda79b329567ea051ac67a129075f4e54d4f350f3a3e`. Runtime ONNX 1.32.0, CPU export d9399ad9426d6e78ffd9a6b1792adb91e480776c. Two identical-input reports gave zero changed decisions, flags or compared rates. Eight synthetic text cases evaluated, zero skipped. Seven have authored answers. One pending loanword has no human label and does not count toward correctness. No independent, adjudicated or real-speech samples were evaluated.

| Metric | Development | Regression |
|---|---:|---:|
| Labeled | 6/7 | 1/1 |
| True acceptance / true rejection counts | 2 / 2 | 0 / 0 |
| False acceptance rate | 0/4 | 0/1 |
| False rejection rate | 0/2 | undefined |
| Acceptance precision / recall | 2/2 and 2/2 | both undefined |
| Abstentions | 2/6 | 1/1 |
| Decision coverage | 4/6 | 0/1 |
| Selective accuracy | 4/4 | undefined |
| Critical precision / recall | 4/4 and 4/4 | 1/1 and 1/1 |
| Mean strict WER / CER | 50.00% / 29.95% | 66.67% / 55.56% |
| Mean normalized WER / CER | 26.19% / 19.97% | 33.33% / 44.44% |

The one regression deliberately confronts a unit conflict across scripts. A flag plus abstention prevents an unsafe experimental zero. Zero false accepts with zero decisions is uninformative about recognition quality. Mean lexical rates cover all seven development rows and the one regression, including pending text. These are authored contrasts, with no probability sample or justified confidence interval. [Definitions and denominators](docs/methodology.md).

## Local performance

Windows, Python 3.14.7, GenuineIntel Family 6 Model 140 Stepping 1, four logical CPUs. Two process runs, before and after the last changes. The first run motivated reuse of normalized alignment. Both runs include isolated measurements of duplicate and reused computation. Values vary with load and caching. No provider latency is included.

| Measurement | Initial | Final |
|---|---:|---:|
| Strict pair, median of 30 | 0.0368 ms | 0.0387 ms |
| Normalize both strings, median of 30 | 0.0185 ms | 0.0286 ms |
| Duplicate vs reused work, median of 30 | 0.1402 / 0.0647 ms | 0.2487 / 0.1011 ms |
| Strict pair repeated 120 times, median of 10 | 3.3663 ms | 4.2765 ms |
| First model load and prediction, one call | 581.31 ms | 884.63 ms |
| Warm prediction, median of 10 | 22.07 ms | 46.10 ms |
| Cross-script analysis, median of 10 | 126.59 ms | 55.21 ms |
| Frozen 52-case throughput | 27.24 rows/s | 60.23 rows/s |
| Twelve local analyses on four threads | 687.02 ms | 527.78 ms |
| Python allocation peak for warm eight-case study | 244,812 bytes | 272,653 bytes |

The short pair contains Hindi, English and a quantity. All twelve concurrent outputs agreed in each run. The two-entry model session cache recorded 138 hits and two misses by the end of each frozen run. Sessions are reused, and model calls are lock-protected. The memory measure excludes native model allocations and prior sessions. These probes measure local function calls. No HTTP throughput or causal end-to-end speedup is inferred.

## Privacy and open evidence

Read-only history inspection found 41 stored runs, including four V7 records. Their experimental counts were 2/14, 5/14, 1/13 and 1/13. The latter two shared a digest. Counting the repeated digest once reconstructs 8/41 (19.51%). Neither the deduplication assumption nor the 3/41 manual interpretation (7.32%) verifies the original words. V7 rows lacked raw transcripts and references. The only project recording located was a 7.872-second WAV without a verified connection to those cases. No audio left the machine.

Metrics-only history checks found zero rows with raw text, normalized references or diagnostic spans in the inspected subset. Existing save logic removes alignments and transcript-bearing fields. Retained history, free-text run names, public metadata and exports can still carry sensitive information. The existing synthetic cache is plaintext, opt-in and separate from this workflow. Provider errors use sanitized messages. The study endpoint does not persist inputs. Annotation exports include transcripts, so keep them private.

No Sarvam requests or charges in V9. No live smoke repeated. External checks were limited to public pricing and public package advisories. Bandit reported no medium-or-higher findings. pip-audit and npm audit reported no known vulnerabilities at check time. These checks cannot guarantee security. No secrets, audio, private source or dataset contents were provided to advisory services.
