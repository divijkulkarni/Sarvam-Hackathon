# VoiceBench AI product consolidation

**Find where speech AI breaks.**

VoiceBench AI is a speech recognition evaluation and robustness benchmarking platform focused on Hindi and Marathi, including Romanized and English code-mixed speech. It helps identify transcription errors, investigate cross-script differences, detect potential critical meaning changes and measure recognition behavior under controlled audio conditions.

## Product boundary

The home page, metadata, API description, help, reports, README and demonstration instructions now identify Hindi and Marathi as the evaluation focus. The former broad India-wide description and primary list of 23 language choices are retired. No independent accuracy study or final real-speech benchmark has been completed. Engineering regression counts establish reproducibility only.

| Capability | Scope |
|---|---|
| Sarvam transcription | Live with key and per-run confirmation. The server retains its existing provider identifiers. |
| Input language | Hindi (hi-IN), Marathi (mr-IN), Auto detect (unknown). Choose the base language for Hindi-English or Marathi-English. No new language code. |
| Other languages | Archived results and provider API remain readable. Out-of-scope results carry a warning when a specific outside route is present. Advanced dataset language labels are annotations. |
| Local comparison | Strict and normalized lexical metrics remain separate. IndicXlit is optional. Cross-script estimates and ranked alternatives are experimental. |
| Meaning checks | Numbers and negation are partial. Currency requires explicit markers. Check names, temporal references, numeric ambiguity and scope manually. Unsupported evaluation and missing evidence cannot establish safety. |

## Workflow and existing routes

1. **Evaluate Speech** retains the Studio route. Choose the input language and run mode at the top. Upload or record, inspect quality and trim, provide a checked reference and mark critical words. The provider model, output mode and hints appear only in Live. Review costs and confirm before any transfer.
2. **Stress Lab** reuses the same settings and clip. Quick includes Clean, 20, 10 and 5 dB. Local preview is available before sending audio. A sweep already includes Clean.
3. **Results** opens the current Benchmark Results view. It displays an empty state before a result is loaded. The active standalone Live result can replay the attached original. Read condition rows, reference and hypothesis, review flags and uncertainty, then export JSON immediately. Advanced candidate details are collapsible. Automatic WER never treats beam membership as proof.
4. **History** retains pin, compare, replay, export and deletion. Sample entries are marked simulated. Metrics-only records can lack text and columns. Replays do not restore recordings.
5. **Advanced** retains the Datasets route, Settings, dataset manifests, clean Live batch runs, evaluator studies, human annotation, local text validation and optional synthetic speech. Research-only tools remain available. No dataset was imported for this work.

## Sample correction

Before consolidation, POST /api/runs accepted generated 200 Hz and 440 Hz tones in Sample mode and returned an identical Hinglish booking transcript for each with zero provider calls. The sample branch previously computed a transformed audio duration and supplied unrelated text.

After consolidation both submissions return 422. Files remain usable for local inspection and preview. The UI blocks Run sample with an attached recording and blocks dataset execution outside Live. Use Explore Demo or a file-free Sample comparison with Use demo reference. The user may supply an alternative text reference to inspect scoring. Condition labels represent fixed examples. No measured audio duration, provider latency or speech robustness is implied. Both the bundled demo and new text jobs indicate simulation in JSON. Old reports retain their original source and get visible provenance.

This is an intentional request-contract change. Existing clients sending Sample plus a file must omit the file for illustrative text, or choose Live with explicit approval to transcribe audio. There is no automatic paid fallback. Dataset UI tests use intercepted Live responses. They do not exercise a provider account.

## Remaining limitations

The UI reports per-run results. A final multi-speaker analysis still requires grouping exports by speaker, condition and reference. No fabricated aggregate or population estimate was added. The optional model, reviewer expertise, informed consent, pricing verification and spending approval remain operational prerequisites for the full experiment. The prior sample rows cannot be converted into real speech measurements.

See [benchmark protocol](VOICEBENCH_FINAL_BENCHMARK_PROTOCOL.md), [cross-script evidence](VOICEBENCH_FINAL_CROSS_SCRIPT_REPORT.md) and [verification log](VOICEBENCH_FINAL_PROGRESS.md).
