# VoiceBench multilingual V7

Verified clean test/multilingual-v7 at 49e8fdd. test/multilingual-v6 points to the same commit. No branch switches or commits. Python 3.14.7 in VoiceBenchXlit. Baseline 388 tests reported, pending local verification.

V6 routes only the hypothesis from audio metadata, calculates Devanagari-only character readings and leaves Enhanced rows empty on script differences. Next: independent routing and projections, separate estimated aggregates, UI and offline tests.

Stage 1: shared explicit/audio routing, independent predictions, bounded alignment memory, guarded spelling evidence, projected CER and isolated Enhanced estimates implemented. Initial targeted run 68/69. Restored the unresolved-column contract (unverified proposals still need review). Sarvam documents POST /transliterate but no reliable equivalence guarantee. Next run core tests, wire UI and exports, then full checks.

Stage 2: 69 focused tests passed including real CPU inference. Added condition estimates in Enhanced, CSV, Markdown, JSON, history and paired baseline display. Strict/normalized and score-based thresholds stay separate. Next: V7 regression cases, complete suites and documentation.

Stage 3 complete. Used the existing VoiceBenchXlit Python 3.14.7 and verified local INT8 artifacts. No dependency installs, paid calls, deployment, branch changes, commits or pushes. No changes to the V6 branch. Official API checked at https://docs.sarvam.ai/api-reference/text/transliterate-text. No external inference added.

Final results
- python -m pytest backend -q --tb=short: 383 passed, one existing Starlette warning. First full run exposed a privacy-test false alarm when latency contained 2.200016751885414e-06. The assertion now checks strings recursively and numeric equality for floats.
- python -m pytest backend/integration_xlit.py -q: four real-model cases passed including loanword positives and a changed word. Ruff passed.
- npm.cmd --prefix frontend run lint, run build (tsc and Vite) and test passed. 20 Playwright cases including Enhanced, CSV and exports. 407 passing cases total.
- Local hi-IN metadata replay, no provider request: prior ticket example 19.05% V6-style proposal WER in the intermediate replay, 14.29% V7 estimated WER and 8.93% projected CER after variant handling. Both ticket instances and budget remain unresolved. Software/hospital/phone probe 0% estimated WER and 4.35% projected CER. Nikhil sentence 0% estimated WER and 3.70% projected CER. These are development probes, not an accuracy benchmark.

Outstanding: no verified token language classifier, no independent bilingual validation, uncertain names, loanwords and homophones. No direct model scoring for unsupported scripts. Estimates intentionally stay outside validated Enhanced scores. Original history unchanged. Exact next steps: start the branch locally with the existing interpreter, open an offline Sample run with a Hindi reference in native script, select Enhanced, compare stress rows, export JSON and replay history. Before any promotion collect independent adjudicated code-mixed positives and negative controls across all target languages, measure false merges and rejections and review the release gate. No paid request is needed for offline replay.

## Follow-up · v7-cycle-1

Root cause: greedy forward टिकेट and बजेट disagreed with टिकट and बजट. Greedy reverse tikat and bajat also disagreed. Added bounded bidirectional verification for inherent versus explicit e in closed final syllables. The native side freezes its own proposal before alignment. Initial recorded offline replay: estimated WER 14.29% → 0%, projected CER 8.93% → 1.79%. Added independent-script and negative regression probes. Next: finish full suite and record limitations.

### Follow-up verification complete

Original offline replay with hi-IN audio metadata and the actual local INT8 model: 3/21 estimated word edits → 0/21. Projected character edits 10/112 → 2/112. The residual book/buk distinction is retained. Evidence: 2 literal protected tokens, 13 readings, 3 reciprocal proposals and 3 cycle-supported loanword proposals. Strict and normalized source scores stay separate. No increase in literal confirmations or validated accuracy is implied.

Native processing alone checks a closed final Indic syllable with an inherent vowel against the corresponding explicit e spelling. The same frozen model must supply support for the Latin spelling under both forms and re-encode it to the expanded form with the original still present in the bounded beam. The independently computed Latin proposal must also predict the exact expanded form for loanword credit. No candidate is chosen by edit distance against a reference. CER uses the fixed projection. This is a hypothesis about spelling, not proof of English origin. The beam has width eight, a four-log-weight cutoff and 48 decoder steps. Extra work is bounded to 32 distinct native probes per side. No loaded word list, network lookup or training.

New regression and unseen probes (development evidence only, no guarantee of training disjointness):
- Hindi model and cricket spelling variants and Gujarati server hotel network passed in both directions. Real-model contrasts detected all 12 negative cases, including socket/rocket, named entities, short/long vowels, omitted negation, values, currencies and identifiers. Zero complete false matches observed in those 12, not a population estimate.
- Post-implementation code-mixed probes: hotel manager ने parcel bheja scored 0% WER / 0% projected CER, versus 20% / 10.34% with बेचा replacing भेजा. Printer scanner modem battery scored 0% / 0%, versus 25% / 3.45% with मॉडल replacing मोडेम. Laptop में router reset karo scored 20% / 0% because reset lacked word evidence. Changing reset to repair scored 20% / 14.29%. Projected spelling equality alone earns no WER credit.
- Bengali model software phone was 33.33% / 10% and Marathi coffee phone was 50% / 16.67%. Unresolved spelling and loanword recall remain limitations. The new rule is script-specific, not universal. Names and homophones can still be confused. Experimental estimates remain separate from validated thresholds. Previous estimate methods are excluded from paired delta display.

Final checks on test/multilingual-v7: 384 backend pytest passed (one Starlette warning), 20 explicit real IndicXlit integration tests passed, 20 Playwright tests passed. Total 424, all previous 407 retained. Ruff, frontend lint, TypeScript noEmit, Vite build, postbuild and git diff --check passed. Existing lucide-react bundling warnings remain. Original VoiceBenchXlit environment reused. No paid API calls or new dependencies. No commit, merge, push or deployment. HEAD and test/multilingual-v6 still at 49e8fdd.

Next: blinded native-speaker adjudication for additional loanword spellings and near-matches, particularly names, before any change to validated scoring. Do not use this replay as a calibration target.
