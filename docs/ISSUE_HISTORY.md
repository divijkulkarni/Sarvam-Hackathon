# Issue history

[Development journey](DEVELOPMENT_JOURNEY.md) · [Evidence](BENCHMARK_RESULTS.md) · [Decisions](ENGINEERING_DECISIONS.md) · [Limits](KNOWN_LIMITATIONS.md) · [Home](../README.md)

The first 45 IDs and titles follow the owner’s *Complete Development and Issue Timeline*. The *Complete Project Handover* supplies implementation context through the V8 branch. Both predate V8 implementation. Later numbers are retrospective documentation IDs, independent of GitHub tickets. The audit references F01–F23 and F-IA1–3 retain their original numbering. Related findings document distinct checkpoints and may overlap. Do not count this list as unique software defects.

Status describes the demonstrated failure at freeze or submission review. Resolved applies to the tested case. Mitigated indicates a safeguard. Partially resolved leaves related cases open. Rejected approach records a discarded design. Known limitation marks a scope boundary. Unverified means the available evidence cannot establish the outcome. A successful software check cannot adjudicate a recording.

## Navigation

| IDs | Milestone |
| --- | --- |
| 001–015 | [Prototype through V4](#prototype-through-v4) |
| 016–024 | [V5 and V6](#rejected-v5-and-consolidated-v6) |
| 025–045 | [V7 and the handover](#v7-and-the-v8-handover) |
| 046–060 | [Validation through hybrid review](#validation-v9-and-hybrid-review) |
| 061–083 | [Audit F01–F23](#comprehensive-audit-and-remediation) |
| 084–095 | [Linguistic and independent review](#linguistic-and-independent-review) |
| 096–103 | [Release and submission](#release-and-submission) |

Partially resolved (17) · Mitigated (29) · Resolved (29) · Rejected approach (3) · Known limitation (18) · Unverified (7)

## Prototype through V4

### ISSUE-001: Cross-script WER inflation

**Prototype · Evaluator · Partially resolved**

| Field | Record |
| --- | --- |
| Observed | Near-100% WER on plausible readings |
| Cause | Literal tokens use different scripts |
| Attempt | Tried canonicalization and projections |
| Decision | Keep literal scores and separate diagnostics |
| Evidence | Phase 1 · V3 strict 100%, enhanced 0% on one familiar case |

### ISSUE-002: Number representation mismatch

**Prototype · Evaluator · Partially resolved**

| Field | Record |
| --- | --- |
| Observed | Speech and digits diverged |
| Cause | Unequal number spans |
| Attempt | Parse typed quantities |
| Decision | Preserve uncertain forms |
| Evidence | Phase 1 · V8.1 fractional regressions and F05 |

### ISSUE-003: Currency representation mismatch

**Prototype · Evaluator · Partially resolved**

| Field | Record |
| --- | --- |
| Observed | Amounts penalized across formats |
| Cause | Currency aliases and grouping varied |
| Attempt | Compare INR entities |
| Decision | Require value and currency evidence |
| Evidence | Phase 1 · V2 replay and F05 |

### ISSUE-004: False negation warnings

**Prototype · Evaluator · Partially resolved**

| Field | Record |
| --- | --- |
| Observed | Equivalent negatives flagged |
| Cause | Cross-script forms disrupted matching |
| Attempt | Test scoped negators |
| Decision | Preserve class and order |
| Evidence | Phase 1 · V8 cases 23–25, backend negation controls |

### ISSUE-005: Raw positional alignment

**Prototype · Evaluator · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Following words shifted |
| Cause | Unequal span lengths broke index pairing |
| Attempt | Align canonical spans |
| Decision | Keep source offsets and edit paths |
| Evidence | Phase 1 · V6 patch report and suffix tests |

### ISSUE-006: Unrecognized currency variant

**V2 · Evaluator · Resolved**

| Field | Record |
| --- | --- |
| Observed | रुपीस missed |
| Cause | Absent rupee spelling |
| Attempt | Extend currency parsing |
| Decision | Recognize the evidenced currency form |
| Evidence | Phase 3 · 997f086 and subsequent INR controls |

### ISSUE-007: Failure on a new sentence

**V3 · Evaluator · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Unfamiliar flight example lost enhanced scores |
| Cause | Closed vocabulary coverage |
| Attempt | Try new utterances |
| Decision | Use open proposals and allow abstention |
| Evidence | Phase 4 · V3 failure, V4 null policy |

### ISSUE-008: Benchmark-specific vocabulary dependence

**V3 · Evaluator · Rejected approach**

| Field | Record |
| --- | --- |
| Observed | Familiar utterance appeared perfect |
| Cause | Dictionary overlapped evaluation material |
| Attempt | Inspect coverage on unknown words |
| Decision | Reject benchmark dictionaries |
| Evidence | Phase 4 · V3 flight contrast and V4 source |

### ISSUE-009: Hardware limitations

**Feasibility · Dependency · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Heavy local inference impractical |
| Cause | Two CPU cores, 8 GB RAM, no CUDA |
| Attempt | Compare CPU runtimes |
| Decision | Make INT8 optional |
| Evidence | Phase 5 · Feasibility probe ran both directions |

### ISSUE-010: Dependency compatibility

**Feasibility · Dependency · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Original wrapper failed installation |
| Cause | Fairseq resolution on Python 3.14 wheel-only setup |
| Attempt | Dry-run wrapper and ONNX |
| Decision | Use pinned ONNX CPU artifacts |
| Evidence | Phase 5 · Feasibility report and 35 freeze integrations |

### ISSUE-011: Alternative transliteration limitations

**Feasibility · Dependency · Rejected approach**

| Field | Record |
| --- | --- |
| Observed | Informal Roman forms lacked reliable coverage |
| Cause | Script conversion cannot infer all spellings |
| Attempt | Review converters, licenses and dependencies |
| Decision | Reject deterministic conversion as sole judge |
| Evidence | Phase 5 · Feasibility comparison |

### ISSUE-012: Transliteration ambiguity

**Feasibility · Model · Known limitation**

| Field | Record |
| --- | --- |
| Observed | Exact direction results differed |
| Cause | Multiple spellings and ambiguous readings |
| Attempt | Sample Dakshina both ways |
| Decision | Treat candidates as evidence |
| Evidence | Phase 5 · Pilot approximately 60.7% forward and 32.7% reverse |

### ISSUE-013: Enhanced cross-script scoring unavailable

**V4 · Evaluator · Known limitation**

| Field | Record |
| --- | --- |
| Observed | Validated enhanced score missing |
| Cause | Equivalence lacked validation |
| Attempt | Separate projections from literal scores |
| Decision | Retain unavailable state when unsupported |
| Evidence | Phase 6 · V4 policy and 8af78cb |

### ISSUE-014: Excessive transliteration uncertainty

**V4 · Model · Known limitation**

| Field | Record |
| --- | --- |
| Observed | Many spans ambiguous |
| Cause | Top predictions varied by direction |
| Attempt | Wider pilot and candidate review |
| Decision | Display uncertainty |
| Evidence | Phase 6 · Later pilot about 64.22% forward and 33.11% reverse |

### ISSUE-015: Misaligned diagnostic spans

**V4 · Display · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Number phrases shifted highlights |
| Cause | Raw positions survived canonicalization |
| Attempt | Test source offsets |
| Decision | Drive diagnostics from canonical alignment |
| Evidence | Phase 6 · V6 patch report |

## Rejected V5 and consolidated V6

### ISSUE-016: Patch application failure

**V5 · Tooling · Mitigated**

| Field | Record |
| --- | --- |
| Observed | V5 patch would not apply |
| Cause | Line endings and whitespace differed |
| Attempt | Inspect patch context |
| Decision | Discard unsafe patch and consolidate |
| Evidence | Phase 7 · Phase 7 rejection and V6 checkpoint |

### ISSUE-017: Phonetic over-normalization

**V5 · Evaluator · Rejected approach**

| Field | Record |
| --- | --- |
| Observed | Distinct sounds could collapse |
| Cause | Broad phonetic folding |
| Attempt | Compare consonant contrasts |
| Decision | Reject unconditional folding |
| Evidence | Phase 7 · V6 distinction checks and F-IA1 |

### ISSUE-018: Duplicated alignment logic

**V5 · Architecture · Resolved**

| Field | Record |
| --- | --- |
| Observed | Two diagnostic alignments coexisted |
| Cause | New logic left old path in place |
| Attempt | Review competing paths |
| Decision | Keep one canonical diagnostic alignment |
| Evidence | Phase 7 · V6 patch report |

### ISSUE-019: Insufficient protected-information handling

**V5 · Evaluator · Partially resolved**

| Field | Record |
| --- | --- |
| Observed | Critical edits could escape review |
| Cause | Protection rules incomplete |
| Attempt | Test contrasting fields |
| Decision | Block unsupported zero and retain review |
| Evidence | Phase 7 · V9 unit controls, F04 and F13 |

### ISSUE-020: CRLF patch incompatibility

**V6 · Tooling · Resolved**

| Field | Record |
| --- | --- |
| Observed | Multiple V6 hunks failed |
| Cause | CRLF context mismatch |
| Attempt | Retry with whitespace tolerance |
| Decision | Inspect resulting source before build |
| Evidence | Phase 8 · Phase 8 and 49e8fdd |

### ISSUE-021: Frontend TypeScript compilation failure

**V6 · Build · Resolved**

| Field | Record |
| --- | --- |
| Observed | Report parser raised TS1381 |
| Cause | Duplicate JSX fragments |
| Attempt | Remove leftover code |
| Decision | Require successful build before UI tests |
| Evidence | Phase 8 · Phase 8 rebuild and 20 browser passes |

### ISSUE-022: Browser tests against stale frontend output

**V6 · Testing · Resolved**

| Field | Record |
| --- | --- |
| Observed | Only 17 of 20 passed initially |
| Cause | Failed build left stale output |
| Attempt | Rebuild frontend and rerun |
| Decision | Test current production output |
| Evidence | Phase 8 · Phase 8 final 20 of 20 |

### ISSUE-023: Asymmetric automatic language routing

**V6 Live · Evaluator · Resolved**

| Field | Record |
| --- | --- |
| Observed | Reference stayed unknown |
| Cause | Audio hint applied to output only |
| Attempt | Compare explicit Hindi routing |
| Decision | Share routing evidence, predict separately |
| Evidence | Phase 9 · V7 progress and routing tests |

### ISSUE-024: Language routing alone insufficient

**V6 Live · Model · Known limitation**

| Field | Record |
| --- | --- |
| Observed | Language choice left errors |
| Cause | A language hint cannot determine loanword spellings |
| Attempt | Force Hindi in probe |
| Decision | Preserve ambiguity |
| Evidence | Phase 9 · Phase 9 experimental 28.6% to 19% |

## V7 and the V8 handover

### ISSUE-025: Gemini execution failure

**V7 attempts · Agent · Unverified**

| Field | Record |
| --- | --- |
| Observed | No usable V7 delivered |
| Cause | Underlying execution failure undocumented |
| Attempt | Try another implementation workflow |
| Decision | Accept only verifiable source |
| Evidence | Phase 10 · Phase 10, later V7 checkpoint independent |

### ISSUE-026: Coding-agent quota exhaustion

**V7 attempts · Agent · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Next implementation stopped |
| Cause | Execution quota reached |
| Attempt | Handoff and persist progress |
| Decision | Resume from a known checkpoint |
| Evidence | Phase 10 · Phase 10 and V7 progress |

### ISSUE-027: Remaining loanword mismatches

**V7 initial · Model · Partially resolved**

| Field | Record |
| --- | --- |
| Observed | Two ticket occurrences and budget remained |
| Cause | Spelling evidence incomplete |
| Attempt | Test constrained spelling support |
| Decision | Avoid word-specific credit |
| Evidence | Phase 11 · Initial 14.29%, refined familiar case 0% |

### ISSUE-028: Potential false confidence from a familiar benchmark

**V7 refined · Method · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Zero on repeated example |
| Cause | Repeated development exposure |
| Attempt | Try three unfamiliar clips |
| Decision | Treat familiar case as regression only |
| Evidence | Phase 12 · Phases 14–17 all nonzero |

### ISSUE-029: Non-Devanagari performance concerns

**V7 refined · Method · Known limitation**

| Field | Record |
| --- | --- |
| Observed | Small language probes had high error |
| Cause | Sample too small to identify a general cause |
| Attempt | Compare Bengali and Marathi |
| Decision | Limit claims to tested workflows |
| Evidence | Phase 12 · V7 progress, 33.33% and 50% probes |

### ISSUE-030: Incomplete independent reproducibility

**V7 audit · Dependency · Partially resolved**

| Field | Record |
| --- | --- |
| Observed | External model rerun failed eight checks |
| Cause | Local model files absent |
| Attempt | Separate ordinary and installed-model runs |
| Decision | Require explicit model setup |
| Evidence | Phase 13 · 384 ordinary, 12 of 20 integrations externally, browser unverified there |

### ISSUE-031: Word-level architecture limitations

**V7 audit · Architecture · Partially resolved**

| Field | Record |
| --- | --- |
| Observed | Weak context on ambiguous words |
| Cause | Word-level matching lacks full sentence interpretation |
| Attempt | Add span and neighbor diagnostics |
| Decision | Abstain on unsupported equivalence |
| Evidence | Phase 13 · V9 study and 68-case replay |

### ISSUE-032: Protected negation false substitution

**V7 technical · Evaluator · Resolved**

| Field | Record |
| --- | --- |
| Observed | nahi and नहीं charged an edit |
| Cause | Different projected spellings |
| Attempt | Scope negative forms |
| Decision | Accept evidenced diagnostic case only |
| Evidence | Phase 14 · V8 token probe 100% to 0% experimental WER |

### ISSUE-033: Informal Roman vowel mismatch

**V7 technical · Evaluator · Resolved**

| Field | Record |
| --- | --- |
| Observed | padega differed from reverse padegaa |
| Cause | Final vowel length variant |
| Attempt | Test model-backed ending rule |
| Decision | Restrict final-vowel treatment |
| Evidence | Phase 14 · V8 token probe 100% to 0% experimental WER |

### ISSUE-034: English medical loanword false substitution

**V7 medical · Model · Known limitation**

| Field | Record |
| --- | --- |
| Observed | Cholesterol remained unresolved |
| Cause | No exact target cycle in probe |
| Attempt | Inspect both beams |
| Decision | Retain human review |
| Evidence | Phase 15 · Cross-script replay found neither exact target |

### ISSUE-035: English weekday false substitution

**V7 medical · Model · Known limitation**

| Field | Record |
| --- | --- |
| Observed | Monday remained an edit even with मंडे |
| Cause | One-way evidence |
| Attempt | Compare intended spelling with observed weekday |
| Decision | Keep lexical and weekday checks independent |
| Evidence | Phase 15 · Cross-script replay, one direction only |

### ISSUE-036: Genuine speech recognition errors

**V7 medical · Speech · Unverified**

| Field | Record |
| --- | --- |
| Observed | Omissions and a different medical procedure |
| Cause | Audio versus reference fidelity unverified |
| Attempt | Separate lexical differences from spelling proposals |
| Decision | Require listening before assigning STT fault |
| Evidence | Phase 15 · Phase 15 manual 21.43% vs experimental 35.71% |

### ISSUE-037: Limited automatic semantic risk detection

**V7 medical · Evaluator · Partially resolved**

| Field | Record |
| --- | --- |
| Observed | Medical change lacked automatic flag |
| Cause | Critical list empty and domain coverage limited |
| Attempt | Inspect explicit critical terms |
| Decision | Keep manual medical review |
| Evidence | Phase 15 · Phase 15 and F04 controls |

### ISSUE-038: Reverse transliteration spelling mismatch

**V7 financial · Model · Known limitation**

| Field | Record |
| --- | --- |
| Observed | Reverse projected back as riverse |
| Cause | Reverse spelling differed |
| Attempt | Inspect greedy and beam evidence |
| Decision | Do not promote beam membership |
| Evidence | Phase 16 · Phase 16 and later mutual-beam replay |

### ISSUE-039: Lack of generalization

**V7 review · Method · Known limitation**

| Field | Record |
| --- | --- |
| Observed | Unseen cases regressed |
| Cause | Familiar case lacked independent coverage |
| Attempt | Compare three unique inputs |
| Decision | Preserve negative and held-out probes |
| Evidence | Phase 17 · 8 edits in 41 reference words |

### ISSUE-040: Insufficient independent multilingual validation

**V7 review · Method · Known limitation**

| Field | Record |
| --- | --- |
| Observed | No broad adjudicated multilingual sample |
| Cause | Author labels and small probes |
| Attempt | Add split fixtures and external positives |
| Decision | Restrict accuracy claims |
| Evidence | Phase 17 · VCRD provenance and F14 |

### ISSUE-041: Manual testing bottleneck

**V7 review · Workflow · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Manual recording slowed iteration |
| Cause | Repeated speech needed for each trial |
| Attempt | Reuse saved text and synthetic probes |
| Decision | Separate software checks from speaker studies |
| Evidence | Phase 17 · 52-row replay and V8 synthetic case |

### ISSUE-042: Missing automated synthetic benchmark generation

**Validation plan · Testing · Resolved**

| Field | Record |
| --- | --- |
| Observed | No confirmed automated synthesis loop |
| Cause | Batch UI alone lacked the pipeline |
| Attempt | Add dry planning and approved synthesis |
| Decision | Keep synthetic tooling opt-in |
| Evidence | Phase 18 · V8 validation records one Hindi round trip |

### ISSUE-043: Missing independent text-only validation framework

**Validation plan · Testing · Resolved**

| Field | Record |
| --- | --- |
| Observed | No dedicated text validation framework |
| Cause | Unit checks lacked versioned partitions |
| Attempt | Add schema 1 and study schema 2 |
| Decision | Track outcomes apart from STT |
| Evidence | Phase 18 · 52-row comparison and V9 study |

### ISSUE-044: Untracked progress report

**V8 handoff · Repository · Resolved**

| Field | Record |
| --- | --- |
| Observed | Progress report appeared untracked |
| Cause | Checkpoint initially omitted it |
| Attempt | Check Git objects |
| Decision | Preserve progress separately |
| Evidence | Phase 19 · 71b9ac5 includes V7 progress |

### ISSUE-045: Codex weekly quota

**V8 handoff · Agent · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Continuation at risk |
| Cause | Development capacity limit |
| Attempt | Prepare portable handover |
| Decision | Resume from reports and source |
| Evidence | Phase 19 · V8 baseline reproduced 424 tests |

## Validation, V9 and hybrid review

### ISSUE-046: JSON picker collision

**V8 · Testing · Resolved**

| Field | Record |
| --- | --- |
| Observed | Two audio manifest tests selected the new input |
| Cause | Selectors overlapped |
| Attempt | Reproduce 19/21 |
| Decision | Distinguish the validation picker by type |
| Evidence | V8 progress, 21/21 rerun |

### ISSUE-047: Flag recall on scoped negatives

**V8 · Evaluator · Partially resolved**

| Field | Record |
| --- | --- |
| Observed | Expected flags only 5/8 |
| Cause | Missing contextual negator handling |
| Attempt | Add scoped contrasts and replay |
| Decision | Limit claim to the authored cases |
| Evidence | V8 validation 8/8 expected flags, precision separate |

### ISSUE-048: Sign and decimal loss

**V8.1 · Evaluator · Resolved**

| Field | Record |
| --- | --- |
| Observed | .5 mg could become 5 mg |
| Cause | Numeric punctuation stripped |
| Attempt | Probe fractions, percent and sign |
| Decision | Preserve separators and abstain on shorthand |
| Evidence | 15 added V8.1 regressions |

### ISSUE-049: Negator-class substitutions

**V8.1 · Evaluator · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Equal counts concealed a change of prohibition |
| Cause | Count ignored class and order |
| Attempt | Compare ordered classes |
| Decision | Keep protected conflicts visible |
| Evidence | V8 progress and test_v8 |

### ISSUE-050: Optional validation targets distorted preservation

**V8.1 · Method · Resolved**

| Field | Record |
| --- | --- |
| Observed | Unspecified edit totals penalized rows |
| Cause | Missing targets counted |
| Attempt | Replay only specified expectations |
| Decision | Exclude absent targets without changing labels |
| Evidence | V8.1 progress, 52-row comparison |

### ISSUE-051: Unit conflict could score zero

**V9 · Evaluator · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Mixed scripts hid mg/Mg and mW/MW |
| Cause | Case distinctions lost across fields |
| Attempt | Probe SI case contrasts |
| Decision | Withhold conflicting experimental zero |
| Evidence | V9 progress and study tests |

### ISSUE-052: Local study transfer boundary

**V9 · Privacy · Resolved**

| Field | Record |
| --- | --- |
| Observed | Study import could be offered outside intended scope |
| Cause | Browser and server gates insufficient |
| Attempt | Test redirection and permission |
| Decision | Gate before selection and parsing, reject redirects |
| Evidence | V9 privacy test among 23 browser passes |

### ISSUE-053: Intermittent in-flight mock failure

**V9 · Testing · Resolved**

| Field | Record |
| --- | --- |
| Observed | One full run failed under load |
| Cause | Unsynchronized test timing |
| Attempt | Reproduce under suite load |
| Decision | Use events in mock only |
| Evidence | V9 final 471 + 20 + 23 |

### ISSUE-054: Spoken decimal split at point

**V9 review · Evaluator · Partially resolved**

| Field | Record |
| --- | --- |
| Observed | Bare 500 conflicted with INR 500.50 |
| Cause | Partial parse dropped fractional sequence |
| Attempt | Compare spoken and digit forms |
| Decision | Require complete typed spans and retain ambiguity |
| Evidence | Cross-script replay and F05 amount controls |

### ISSUE-055: Possible weekday replacement

**V9 review · Speech · Unverified**

| Field | Record |
| --- | --- |
| Observed | Output suggested Sunday against Monday |
| Cause | Original audio fidelity unverified |
| Attempt | Compare hypothetical correct spelling and beam ranks |
| Decision | Separate possible weekday change from loanword spelling |
| Evidence | Cross-script replay, Sunday rank four |

### ISSUE-056: Bidirectional beam ambiguity

**V9 review · Model · Known limitation**

| Field | Record |
| --- | --- |
| Observed | Four unresolved words had both targets somewhere |
| Cause | Membership alone cannot distinguish collisions |
| Attempt | Inspect ten loanwords and competing forms |
| Decision | Expose directional evidence without automatic credit |
| Evidence | 68 probes, six unresolved loanwords |

### ISSUE-057: Unverified synthetic truth

**VCRD · Method · Known limitation**

| Field | Record |
| --- | --- |
| Observed | 10,000 authored records lacked independent judgment |
| Cause | Generation labels came from construction |
| Attempt | Check hashes, splits and negative controls |
| Decision | Hold back 1,500 reserved examples |
| Evidence | Manifest and baseline preprocessing |

### ISSUE-058: Abstention obscured low recall

**Baseline · Evaluator · Known limitation**

| Field | Record |
| --- | --- |
| Observed | Only 381 of 1,138 regression transliterations accepted |
| Cause | Conservative admission and unresolved evidence |
| Attempt | Stratify acceptance and abstentions |
| Decision | Publish counts with denominators |
| Evidence | Four rejected, 753 withheld |

### ISSUE-059: Sarvam batch boundary loss

**Hybrid · Integration · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Four jobs lost separators affecting 87 output sides |
| Cause | Provider-side cause unknown |
| Attempt | Validate each returned boundary |
| Decision | Quarantine invalid batches |
| Evidence | 91/95 valid, hybrid comparison |

### ISSUE-060: Structured review failures

**Hybrid · Integration · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Nested enum returned HTTP 400 |
| Cause | Schema incompatibility observed, broader causes uncertain |
| Attempt | Try flat enum and validate every row |
| Decision | Reject incomplete outputs, preserve local review |
| Evidence | 31/63 jobs valid, 412/1,000 valid classifications |

## Comprehensive audit and remediation

### ISSUE-061: F01 · GitHub reproducibility

**Audit · Repository · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Source-only import failed |
| Cause | Tracked tree omitted imports |
| Attempt | Build a dependency allowlist |
| Decision | Ship closure and check fresh install |
| Evidence | Clean installation, isolated import, build and four-row demo in smoke.json. |

### ISSUE-062: F02 · Real-speech evidence

**Audit · Method · Unverified**

| Field | Record |
| --- | --- |
| Observed | No adjudicated speaker estimate |
| Cause | No consented multispeaker corpus |
| Attempt | Review evidence and draft protocol |
| Decision | Withhold population claims |
| Evidence | No outside speech or historical transcripts sent. |

### ISSUE-063: F03 · History privacy

**Audit · Privacy · Resolved**

| Field | Record |
| --- | --- |
| Observed | Forwarded history access succeeded |
| Cause | Missing personal access gate |
| Attempt | Probe forwarded headers |
| Decision | Guard history and validated submission |
| Evidence | test_history_private covers four forwarded headers and protected mode. |

### ISSUE-064: F04 · Critical error detection

**Audit · Evaluator · Partially resolved**

| Field | Record |
| --- | --- |
| Observed | 5 mL and 5 ML conflated |
| Cause | Case folding collapsed SI prefixes |
| Attempt | Probe explicit typed conflicts |
| Decision | Preserve case and critical phrases |
| Evidence | test_local_conflict and test_ambiguity_and_original_evidence plus fields.json. |

### ISSUE-065: F05 · Numeric evaluation

**Audit · Evaluator · Resolved**

| Field | Record |
| --- | --- |
| Observed | Legacy and assisted numeric warnings differed |
| Cause | Separate parsers |
| Attempt | Replay equivalent and unequal amounts |
| Decision | Share local-fields-3 on supported new rows |
| Evidence | test_single_review compares both outputs, currency and decimal negatives in test_local_conflict. |

### ISSUE-066: F06 · Hybrid provider reliability

**Audit · Integration · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Remote review could fail or vary |
| Cause | Quota and malformed outputs |
| Attempt | Mock incomplete responses |
| Decision | Keep previous local result and opt in |
| Evidence | hybrid.spec.ts, remediation.spec.ts, test_hybrid.py. |

### ISSUE-067: F07 · Cross-script evaluation

**Audit · Evaluator · Partially resolved**

| Field | Record |
| --- | --- |
| Observed | Substitutions looked like semantic errors |
| Cause | Script mismatch and mixed diagnostic versions |
| Attempt | Expose unresolved counts |
| Decision | Keep method identifiers and literal scores |
| Evidence | Cross-script regression cases, installed-model tests and archived literal score checks. |

### ISSUE-068: F08 · Credential handling

**Audit · Security · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Earlier credential disclosure reported |
| Cause | Exact disclosure path unconfirmed |
| Attempt | Owner reported rotation, scan locally |
| Decision | Keep keys external, do not infer revocation from scan |
| Evidence | checks.json records 147 selected historical blobs and zero matches. |

### ISSUE-069: F09 · Hackathon readiness

**Audit · Display · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Sample could look like a Live failure |
| Cause | Measurement provenance unclear |
| Attempt | Inspect demo and unchanged synthetic sweep |
| Decision | Label illustrative transcripts |
| Evidence | Demo smoke check and earlier audit speech.json and stress.json. |

### ISSUE-070: F10 · Database reliability

**Audit · Storage · Resolved**

| Field | Record |
| --- | --- |
| Observed | One damaged row broke history |
| Cause | Whole-list parsing failed |
| Attempt | Inject unreadable saved JSON |
| Decision | Skip with count, return 422 on detail, retain data |
| Evidence | test_history_recovery_and_restart and keyboard demo test. All existing valid reports readable. |

### ISSUE-071: F11 · Speech recognition integration

**Audit · Integration · Resolved**

| Field | Record |
| --- | --- |
| Observed | Retry hidden and empty output unlabelled |
| Cause | Attempts and submissions conflated |
| Attempt | Mock connection and empty text |
| Decision | Count attempts, warn and retain deletions |
| Evidence | test_http including failed connection, test_empty_stt. |

### ISSUE-072: F12 · Documentation

**Audit · Dependency · Resolved**

| Field | Record |
| --- | --- |
| Observed | Browser suite required private WAV |
| Cause | Local fixture absent in clean tree |
| Attempt | Install source alone |
| Decision | Generate PCM in memory and include pilot fixture |
| Evidence | Clean test without sample.wav, includes pilot dry test. |

### ISSUE-073: F13 · Linguistic correctness

**Audit · Evaluator · Partially resolved**

| Field | Record |
| --- | --- |
| Observed | Seconds and ambiguous temporal terms |
| Cause | Minute-only clock and contextual ambiguity |
| Attempt | Contrast seconds, meridiems and kaal |
| Decision | Extend parsing and keep ambiguity visible |
| Evidence | Seconds change, invalid clock, AM/PM, negation and ambiguity tests. |

### ISSUE-074: F14 · Dataset quality

**Audit · Method · Known limitation**

| Field | Record |
| --- | --- |
| Observed | Development leakage risk |
| Cause | Nine fixture overlaps plus 40 Hindi and 29 Marathi sentence overlaps |
| Attempt | Inspect split provenance |
| Decision | Keep denominators and disclose overlap |
| Evidence | 2,381 stored batch hashes and nonreserved configured input digests verified. |

### ISSUE-075: F15 · Test quality

**Audit · Testing · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Passing checks missed release failures |
| Cause | No isolated closure and insufficient contrasts |
| Attempt | Add focused regressions |
| Decision | Require fresh source verification |
| Evidence | 34 focused Python and two new browser tests, plus full suites. |

### ISSUE-076: F16 · Frontend functionality

**Audit · Display · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Failures hard to see |
| Cause | Limited failure and keyboard feedback |
| Attempt | Simulate unavailable review |
| Decision | Show skipped records and preserve keyboard access |
| Evidence | Edge suite, simulated unavailable cloud response. |

### ISSUE-077: F17 · Backend quality

**Audit · Architecture · Known limitation**

| Field | Record |
| --- | --- |
| Observed | Active jobs vanish on restart |
| Cause | Memory-only registry |
| Attempt | Reset registry with disposable database |
| Decision | Limit to one process and recover completed records |
| Evidence | Registry reset test on disposable SQLite. No process crash test. |

### ISSUE-078: F18 · Scientific methodology

**Audit · Method · Known limitation**

| Field | Record |
| --- | --- |
| Observed | Selection bias in evaluator claims |
| Cause | Development labels reused |
| Attempt | Review archived benchmark provenance |
| Decision | Keep benchmark descriptive |
| Evidence | Historical evidence checks only. |

### ISSUE-079: F19 · Sarvam transliteration

**Audit · Model · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Projection collisions |
| Cause | Different originals can share a projection |
| Attempt | Probe conflicts |
| Decision | Preserve originals, use suggestions only |
| Evidence | Optional sharing tests and protected conflict tests. |

### ISSUE-080: F20 · Stress Lab effectiveness

**Audit · Method · Known limitation**

| Field | Record |
| --- | --- |
| Observed | No worsening on earlier synthetic clips |
| Cause | Insufficient trial diversity, mechanism unknown |
| Attempt | Compare paired conditions |
| Decision | Report no crossing and await speaker trials |
| Evidence | Earlier paired results only. Human stress experiment pending. |

### ISSUE-081: F21 · Performance

**Audit · Performance · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Slow optional reviews hid prior result |
| Cause | Blocking wait in review UI |
| Attempt | Simulate delay |
| Decision | Keep prior result visible and cap browser wait at 60 s |
| Evidence | Delayed request regression. No fresh cloud latency measurement. |

### ISSUE-082: F22 · Export compatibility

**Audit · Display · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Summary exports omitted detail |
| Cause | Formats carried different fields |
| Attempt | Check historical and current exports |
| Decision | Label summaries and warn about JSON privacy |
| Evidence | Legacy API snapshots, browser export assertions and read-only history check. |

### ISSUE-083: F23 · Groq repeatability

**Audit · Integration · Unverified**

| Field | Record |
| --- | --- |
| Observed | Groq stability undetermined |
| Cause | Rate-limited repeat attempts |
| Attempt | Compare retained observations |
| Decision | Leave missing responses missing |
| Evidence | Earlier audit extra05.json only. |

## Linguistic and independent review

### ISSUE-084: Greedy spelling misses

**Multilingual · Model · Partially resolved**

| Field | Record |
| --- | --- |
| Observed | Seven unresolved items in a saved example |
| Cause | Greedy predictions differed from beam forms |
| Attempt | Inspect alternate projections |
| Decision | Constrain loanword evidence and retain projected CER |
| Evidence | Multilingual report and test_multilingual_remediation |

### ISSUE-085: Marathi reading leaked script marks

**Multilingual · Evaluator · Resolved**

| Field | Record |
| --- | --- |
| Observed | Candra vowel remained untranslated |
| Cause | Reading tables lacked vowel signs |
| Attempt | Probe mixed-script projection |
| Decision | Extend vowel mapping |
| Evidence | Multilingual candra tests |

### ISSUE-086: False missing send command

**Multilingual · Evaluator · Mitigated**

| Field | Record |
| --- | --- |
| Observed | सेंड absent from command forms |
| Cause | Scope checks lacked variant coverage |
| Attempt | Probe ambiguous alternatives |
| Decision | Recognize evidenced forms, keep सैंड distinct |
| Evidence | Multilingual command controls |

### ISSUE-087: Partial label on exact text

**Multilingual · Display · Resolved**

| Field | Record |
| --- | --- |
| Observed | 27/27 looked incomplete |
| Cause | Rule scope and transcript coverage conflated |
| Attempt | Compare exact and mixed cases |
| Decision | Expose exactMatch and comparisonCoverage separately |
| Evidence | Multilingual regression report |

### ISSUE-088: Suffix edits shifted later columns

**Linguistic · Evaluator · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Split Marathi case endings disrupted alignment |
| Cause | Whitespace units differed |
| Attempt | Try constrained stem and ending groups |
| Decision | Retain offsets and literal WER |
| Evidence | Surface tests for ला, वर and मध्ये |

### ISSUE-089: Register variation counted as spelling

**Linguistic · Evaluator · Partially resolved**

| Field | Record |
| --- | --- |
| Observed | Marathi endings differed in context |
| Cause | Inflection needs syntactic evidence |
| Attempt | Check neighboring copula |
| Decision | Limit construction to supported context |
| Evidence | Surface tests for यचे and यचं |

### ISSUE-090: Roman spelling edits hid plausible matches

**Linguistic · Evaluator · Partially resolved**

| Field | Record |
| --- | --- |
| Observed | Same prediction with distinct spelling |
| Cause | Edit path lacked corroboration |
| Attempt | Probe jayla and jayala |
| Decision | Require context and model support |
| Evidence | Surface replay and collision controls |

### ISSUE-091: Coverage confused with error complement

**Metrics · Display · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Extra output could coexist with full coverage |
| Cause | Reference denominator omits insertions |
| Attempt | Compare independent word and character paths |
| Decision | Expose extras alongside WER |
| Evidence | Metrics redesign and independent formulas |

### ISSUE-092: Review interrupted in Stage 5

**Independent · Agent · Resolved**

| Field | Record |
| --- | --- |
| Observed | Full verification outstanding |
| Cause | Execution quota exhausted |
| Attempt | Resume from saved findings |
| Decision | Recheck patches before packaging |
| Evidence | Independent review 815 passes |

### ISSUE-093: F-IA1 vowel collisions

**Independent · Evaluator · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Longer palna and paalna still matched |
| Cause | Four-character guard ignored longer minimal pairs |
| Attempt | Probe shared predictions across lengths |
| Decision | Withhold ambiguous internal length changes |
| Evidence | Independent model tests, reduced recall disclosed |

### ISSUE-094: F-IA2 amount punctuation

**Independent · Evaluator · Resolved**

| Field | Record |
| --- | --- |
| Observed | Wrapped INR failed, symmetric stripping broke .05 |
| Cause | Decimal prefix stripped with wrappers |
| Attempt | Test leading zeros and brackets |
| Decision | Preserve decimal prefixes and offsets |
| Evidence | (.5) and 5 remain distinct |

### ISSUE-095: F-IA3 missing precision notice

**Independent · Display · Resolved**

| Field | Record |
| --- | --- |
| Observed | Equal values hid different written precision |
| Cause | Indicator dropped before context review |
| Attempt | Compare 500.50, 500.5 and 500.05 |
| Decision | Propagate precision cue, block value conflict |
| Evidence | Surface and Edge tests |

## Release and submission

### ISSUE-096: Hindi cancellation false alarm

**Backend freeze · Evaluator · Resolved**

| Field | Record |
| --- | --- |
| Observed | Command flagged at 20, 10 and 5 dB |
| Cause | कैन्सल missing from cancellation vocabulary |
| Attempt | Replay with dropped and intact negation |
| Decision | Add bounded command variant only |
| Evidence | Six new tests and seven invariant rows |

### ISSUE-097: Research controls crowded primary workflow

**UI freeze · Display · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Multiple tools obscured speech steps |
| Cause | Research and everyday actions shared navigation |
| Attempt | Inspect desktop and mobile flows |
| Decision | Move research tools out of primary path |
| Evidence | Product tests and visual checks |

### ISSUE-098: Lexical deletion appeared on wrong word

**UI freeze · Display · Mitigated**

| Field | Record |
| --- | --- |
| Observed | Missing prohibition looked like a neighboring deletion |
| Cause | Minimum-edit and contextual paths differ |
| Attempt | Replay saved omission |
| Decision | Show context spans alongside literal metrics |
| Evidence | UI consolidation replay, 34 conditions |

### ISSUE-099: Print condition and amount category unclear

**UI freeze · Display · Resolved**

| Field | Record |
| --- | --- |
| Observed | First browser pass failed |
| Cause | Presentation lost label context |
| Attempt | Inspect print view and saved categories |
| Decision | Show condition and retain category |
| Evidence | Final Edge 38 passed |

### ISSUE-100: Translation quality unmeasured

**Live freeze · Method · Unverified**

| Field | Record |
| --- | --- |
| Observed | Completed response had no WER |
| Cause | Translation has no comparable literal target |
| Attempt | Inspect saved output metadata |
| Decision | Require bilingual assessment |
| Evidence | One Marathi translation export |

### ISSUE-101: No breakpoint in Hindi sweep

**Live freeze · Method · Known limitation**

| Field | Record |
| --- | --- |
| Observed | Same WER in all seven conditions |
| Cause | Cause undetermined from one clip |
| Attempt | Check each rate and configured limit |
| Decision | Report no observed crossing only |
| Evidence | Seven rows at 18.18%, 25% limit |

### ISSUE-102: Dataset archive addable

**Submission · Privacy · Resolved**

| Field | Record |
| --- | --- |
| Observed | VCRD remained nonignored |
| Cause | Prior patterns covered only specific datasets |
| Attempt | Probe ignored paths |
| Decision | Exclude local corpora and named Live exports |
| Evidence | Git ignore probes and candidate inventory |

### ISSUE-103: Possible private fixture publication

**Submission · Privacy · Unverified**

| Field | Record |
| --- | --- |
| Observed | Saved strings overlap tests and notes |
| Cause | Historical examples reused for regression |
| Attempt | Compare local strings without publishing text |
| Decision | Omit unverified examples from the public source edition |
| Evidence | Six initial matches and one further module found by joining adjacent strings. Five files omitted. Rights to omitted material remain unverified. |
