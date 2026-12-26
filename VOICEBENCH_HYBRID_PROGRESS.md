# V9 controlled evaluation · progress log

## Starting state

- Branch test/multilingual-v8, HEAD 71b9ac593822b6ea1d96c52f21915c2c67936954. Existing work was retained. See [starting status and checksums](reports/hybrid_evaluation/before.json).
- The previous hybrid work already had adapters, a review UI, local fields and a 22-case trial. This extension adds an independent four-way comparison plus a corrected local control, new field safeguards and operational checks. The earlier trial stays in reports/hybrid_v9.
- The immediately preceding test run had 529 backend, 31 real-model and 26 browser tests. The new work used the current working tree in place. No additional clean checkout was created.
- Confirmed credential rotation with the owner and verified configuration without displaying any values. Verified the installed local model and reviewed provider contracts, existing V9 reports, scripts, archived decisions and the proposed number patch.
- All 2,381 baseline batches matched their archived SHA-256 values. Checksums for context, crossscript, metrics, multilingual, provider, routing and xlit matched the original configuration. No original dataset, reserved data or test expectations were changed.

## Selection and collection

1. Froze 1,000 case-folded unique ordered pairs before live calls. A second selection from source batches reproduced all rows and IDs. No regression or reserved examples entered this benchmark. A and the prior implementation had already been developed against inspected material. This experiment is developmental.
2. Estimated 100–150 Sarvam and approximately 65 Groq jobs before pilot, around ₹140–₹160 and under $0.15 at published rates before retries. Local application caps were unset. Configured credentials were used on the server only.
3. All four Sarvam pilot calls preserved the three expected boundaries in each direction. Groq rejected the initial nested enum schema with HTTP 400. One separate diagnostic request confirmed json_validate_failed without retaining raw generation. That one attempt is recorded in verification.json outside the pilot logs. A flat enum worked. A clarified index instruction increased valid span counts on the pilot. Freeze point for the scored run was revision 78ae81ff9f978c0e. Only the last pilot prompt and the two subsequent repeats are comparable for stability.
4. The two providers ran independently, with a single collector and per-job claims. Sarvam grouped separate reference and hypothesis sides. Four boundary failures were quarantined. Mid-run output under partial-123 is incomplete. Use the final report only.
5. Measured a separate local pass and checked each V9 experimental WER against the archive, including unavailable entries. Zero discrepancies. The first run of the same-pair timing probe took 783 ms. The median of five subsequent evaluations in that process was 16 ms. This isolates local warm-up more closely than comparing unrelated pairs.

## Verification

| Check | Outcome |
|---|---|
| Backend Pytest | 547 passed |
| Real IndicXlit integration | 31 passed |
| Edge Playwright | 27 passed |
| Combined | 605 passed |
| Ruff lint and format | Passed |
| Python dependency check | Passed |
| Frontend formatting, TypeScript and production build | Passed |
| Git diff whitespace check | Passed with existing Windows line-ending notices |

The backend emitted a Starlette TestClient deprecation warning. Vite emitted a module directive warning. The browser suite included consent, cancellation, exports, history and offline workflows. Ordinary tests used local mocks or disabled credentials. After refining the server-side request budget guard, all 27 Edge tests passed again.

## Handoff

Use [implementation notes](VOICEBENCH_HYBRID_IMPLEMENTATION.md), [benchmark findings](VOICEBENCH_HYBRID_BENCHMARK.md) and [resume instructions](reports/hybrid_evaluation/README.md). The reports directory is ignored by Git. Preserve local evidence separately if sharing results. No stage, commit, push, reset, merge, deployment, model training or branch change was performed.
