# Feature verification

Row numbers follow section 04. Paths under frontend/src and backend. All checks refer to this audit unless noted. PASS applies to the indicated scope. PARTIAL includes working subfeatures with outstanding verification. See 09 for reproduced changes. Test names omit test_ and file extensions.

|ID|Capability|Result|Component → service · route/store|Evidence|Limits or follow-up|
|---|---|---|---|---|---|
|1|Audio upload|PASS|main.tsx → main, audio · inspect/preview|workflow, audit, signal|Physical mic, waveform precision and playback controls need device review|
|2|Microphone recording|PARTIAL|main.tsx → main, audio · inspect/preview|workflow, audit, signal|Physical mic, waveform precision and playback controls need device review|
|3|Audio playback|PARTIAL|main.tsx → main, audio · inspect/preview|workflow, audit, signal|Physical mic, waveform precision and playback controls need device review|
|4|Audio trimming|PASS|main.tsx → main, audio · inspect/preview|workflow, audit, signal|Physical mic, waveform precision and playback controls need device review|
|5|Audio metadata|PARTIAL|main.tsx → main, audio · inspect/preview|workflow, audit, signal|Physical mic, waveform precision and playback controls need device review|
|6|Waveform rendering|PARTIAL|main.tsx → main, audio · inspect/preview|workflow, audit, signal|Physical mic, waveform precision and playback controls need device review|
|7|Audio quality inspection|PASS|main.tsx → main, audio · inspect/preview|workflow, audit, signal|Physical mic, waveform precision and playback controls need device review|
|8|Reference transcript input|PASS|main.tsx → main, audio · inspect/preview|workflow, audit, signal|Physical mic, waveform precision and playback controls need device review|
|9|Sarvam transcription|PARTIAL|main.tsx → provider · runs/SQLite|contract, api, workflow|Paid recognition and real language accuracy pending|
|10|Automatic language detection|PARTIAL|main.tsx → provider · runs/SQLite|contract, api, workflow|Paid recognition and real language accuracy pending|
|11|Manual language selection|PASS|main.tsx → provider · runs/SQLite|contract, api, workflow|Paid recognition and real language accuracy pending|
|12|Word Error Rate|PASS|Report → metrics/main · runs/SQLite|oracle, metrics, contract|Single clip and fixture calculations only|
|13|Character Error Rate|PASS|Report → metrics/main · runs/SQLite|oracle, metrics, contract|Single clip and fixture calculations only|
|14|Grapheme error rate where implemented|PASS|Report → metrics/main · runs/SQLite|oracle, metrics, contract|Single clip and fixture calculations only|
|15|Latency|PARTIAL|Report → metrics/main · runs/SQLite|oracle, metrics, contract|Single clip and fixture calculations only|
|16|Real-Time Factor|PASS|Report → metrics/main · runs/SQLite|oracle, metrics, contract|Single clip and fixture calculations only|
|17|Sentence Error Rate|PASS|Report → metrics/main · runs/SQLite|oracle, metrics, contract|Single clip and fixture calculations only|
|18|Insertion counts|PASS|Report → metrics/main · runs/SQLite|oracle, metrics, contract|Single clip and fixture calculations only|
|19|Deletion counts|PASS|Report → metrics/main · runs/SQLite|oracle, metrics, contract|Single clip and fixture calculations only|
|20|Substitution counts|PASS|Report → metrics/main · runs/SQLite|oracle, metrics, contract|Single clip and fixture calculations only|
|21|Word alignment|PASS|Report → metrics/main · runs/SQLite|oracle, metrics, contract|Single clip and fixture calculations only|
|22|Cost estimation|PASS|Report → metrics/main · runs/SQLite|oracle, metrics, contract|Single clip and fixture calculations only|
|23|Hindi|PARTIAL|Studio → provider, metrics · runs/SQLite|oracle script corpus, config|Text support only. Recognition not assessed|
|24|Marathi|PARTIAL|Studio → provider, metrics · runs/SQLite|oracle script corpus, config|Text support only. Recognition not assessed|
|25|English|PARTIAL|Studio → provider, metrics · runs/SQLite|oracle script corpus, config|Text support only. Recognition not assessed|
|26|Tamil|PARTIAL|Studio → provider, metrics · runs/SQLite|oracle script corpus, config|Text support only. Recognition not assessed|
|27|Telugu|PARTIAL|Studio → provider, metrics · runs/SQLite|oracle script corpus, config|Text support only. Recognition not assessed|
|28|Bengali|PARTIAL|Studio → provider, metrics · runs/SQLite|oracle script corpus, config|Text support only. Recognition not assessed|
|29|Gujarati|PARTIAL|Studio → provider, metrics · runs/SQLite|oracle script corpus, config|Text support only. Recognition not assessed|
|30|Kannada|PARTIAL|Studio → provider, metrics · runs/SQLite|oracle script corpus, config|Text support only. Recognition not assessed|
|31|Malayalam|PARTIAL|Studio → provider, metrics · runs/SQLite|oracle script corpus, config|Text support only. Recognition not assessed|
|32|Punjabi|PARTIAL|Studio → provider, metrics · runs/SQLite|oracle script corpus, config|Text support only. Recognition not assessed|
|33|Odia|PARTIAL|Studio → provider, metrics · runs/SQLite|oracle script corpus, config|Text support only. Recognition not assessed|
|34|Urdu|PARTIAL|Studio → provider, metrics · runs/SQLite|oracle script corpus, config|Text support only. Recognition not assessed|
|35|Other supported languages|PARTIAL|Studio → provider, metrics · runs/SQLite|oracle script corpus, config|Text support only. Recognition not assessed|
|36|Unicode handling|PASS|Report → metrics · runs/SQLite|oracle, spans|Manual tags only. No language inference or transliteration equivalence|
|37|Native scripts|PASS|Report → metrics · runs/SQLite|oracle, spans|Manual tags only. No language inference or transliteration equivalence|
|38|Mixed scripts|PASS|Report → metrics · runs/SQLite|oracle, spans|Manual tags only. No language inference or transliteration equivalence|
|39|Hinglish|PASS|Report → metrics · runs/SQLite|oracle, spans|Manual tags only. No language inference or transliteration equivalence|
|40|Marathi-English|PASS|Report → metrics · runs/SQLite|oracle, spans|Manual tags only. No language inference or transliteration equivalence|
|41|Code-switching analysis|PARTIAL|Report → metrics · runs/SQLite|oracle, spans|Manual tags only. No language inference or transliteration equivalence|
|42|Regional accent labels|PARTIAL|Report → metrics · runs/SQLite|oracle, spans|Manual tags only. No language inference or transliteration equivalence|
|43|Text normalization|PASS|Report → metrics · runs/SQLite|oracle, spans|Manual tags only. No language inference or transliteration equivalence|
|44|Transliteration handling|PARTIAL|Report → metrics · runs/SQLite|oracle, spans|Manual tags only. No language inference or transliteration equivalence|
|45|Clean baseline|PASS|Stress Lab → audio · preview/runs|signal, audio|DSP only. No scene assets or acoustic calibration|
|46|Traffic noise|MISSING|Absent|Source inventory|Requires implementation and tests|
|47|Office noise|MISSING|Absent|Source inventory|Requires implementation and tests|
|48|Crowd noise|MISSING|Absent|Source inventory|Requires implementation and tests|
|49|Wind noise|MISSING|Absent|Source inventory|Requires implementation and tests|
|50|Cafe noise|MISSING|Absent|Source inventory|Requires implementation and tests|
|51|Background conversation|MISSING|Absent|Source inventory|Requires implementation and tests|
|52|Low volume|PASS|Stress Lab → audio · preview/runs|signal, audio|DSP only. No scene assets or acoustic calibration|
|53|Speech speed changes|PASS|Stress Lab → audio · preview/runs|signal, audio|DSP only. No scene assets or acoustic calibration|
|54|Telephone-quality audio|PARTIAL|Stress Lab → audio · preview/runs|signal, audio|DSP only. No scene assets or acoustic calibration|
|55|Bandwidth limitation|PARTIAL|Stress Lab → audio · preview/runs|signal, audio|DSP only. No scene assets or acoustic calibration|
|56|Clipping|PASS|Stress Lab → audio · preview/runs|signal, audio|DSP only. No scene assets or acoustic calibration|
|57|Reverberation|MISSING|Absent|Source inventory|Requires implementation and tests|
|58|SNR control|PASS|Stress Lab → audio · preview/runs|signal, audio|DSP only. No scene assets or acoustic calibration|
|59|Noise reproducibility|PASS|Stress Lab → audio · preview/runs|signal, audio|DSP only. No scene assets or acoustic calibration|
|60|Robustness curves|PASS|Report → main, metrics · runs/SQLite|api, contract, oracle, audit|No continuous threshold estimate or external job cancellation|
|61|Breaking point analysis|PASS|Report → main, metrics · runs/SQLite|api, contract, oracle, audit|No continuous threshold estimate or external job cancellation|
|62|Progress tracking|PARTIAL|Report → main, metrics · runs/SQLite|api, contract, oracle, audit|No continuous threshold estimate or external job cancellation|
|63|Cancellation|PASS|Report → main, metrics · runs/SQLite|api, contract, oracle, audit|No continuous threshold estimate or external job cancellation|
|64|Failed-condition retry|MISSING|Absent|Source inventory|Requires implementation and tests|
|65|Transcript error heatmap|PASS|Report/Studio → metrics, provider · runs/SQLite|oracle, contract, audit|Review rules and paired fixture only. No general semantic guarantees|
|66|Named entity recognition evaluation|PARTIAL|Report/Studio → metrics, provider · runs/SQLite|oracle, contract, audit|Review rules and paired fixture only. No general semantic guarantees|
|67|Numeric expression evaluation|PARTIAL|Report/Studio → metrics, provider · runs/SQLite|oracle, contract, audit|Review rules and paired fixture only. No general semantic guarantees|
|68|Critical field mismatch detection|PARTIAL|Report/Studio → metrics, provider · runs/SQLite|oracle, contract, audit|Review rules and paired fixture only. No general semantic guarantees|
|69|Negation preservation|PASS|Report/Studio → metrics, provider · runs/SQLite|oracle, contract, audit|Review rules and paired fixture only. No general semantic guarantees|
|70|Semantic risk detection|PARTIAL|Report/Studio → metrics, provider · runs/SQLite|oracle, contract, audit|Review rules and paired fixture only. No general semantic guarantees|
|71|Speech failure fingerprinting|PARTIAL|Report/Studio → metrics, provider · runs/SQLite|oracle, contract, audit|Review rules and paired fixture only. No general semantic guarantees|
|72|AI Benchmark Analyst|MISSING|Absent|Source inventory|Requires implementation and tests|
|73|Deterministic fallback analysis|PASS|Report/Studio → metrics, provider · runs/SQLite|oracle, contract, audit|Review rules and paired fixture only. No general semantic guarantees|
|74|Improve & Retest|PASS|Report/Studio → metrics, provider · runs/SQLite|oracle, contract, audit|Review rules and paired fixture only. No general semantic guarantees|
|75|Keyterm experiments|PARTIAL|Report/Studio → metrics, provider · runs/SQLite|oracle, contract, audit|Review rules and paired fixture only. No general semantic guarantees|
|76|Model comparison|PARTIAL|Report/Studio → metrics, provider · runs/SQLite|oracle, contract, audit|Review rules and paired fixture only. No general semantic guarantees|
|77|Configuration comparison|PARTIAL|Report/Studio → metrics, provider · runs/SQLite|oracle, contract, audit|Review rules and paired fixture only. No general semantic guarantees|
|78|Dashboard|MISSING|Absent|Source inventory|Requires implementation and tests|
|79|Benchmark studio|PASS|main.tsx/Dataset → main · runs/SQLite|workflow, audit, contract|Local features only. No long jobs or multi-user workflows|
|80|Stress Lab page|PASS|main.tsx/Dataset → main · runs/SQLite|workflow, audit, contract|Local features only. No long jobs or multi-user workflows|
|81|Results page|PASS|main.tsx/Dataset → main · runs/SQLite|workflow, audit, contract|Local features only. No long jobs or multi-user workflows|
|82|Model arena|MISSING|Absent|Source inventory|Requires implementation and tests|
|83|Dataset builder|PARTIAL|main.tsx/Dataset → main · runs/SQLite|workflow, audit, contract|Local features only. No long jobs or multi-user workflows|
|84|Batch evaluation|PARTIAL|main.tsx/Dataset → main · runs/SQLite|workflow, audit, contract|Local features only. No long jobs or multi-user workflows|
|85|Benchmark history|PARTIAL|main.tsx/Dataset → main · runs/SQLite|workflow, audit, contract|Local features only. No long jobs or multi-user workflows|
|86|Regression detection|PARTIAL|main.tsx/Dataset → main · runs/SQLite|workflow, audit, contract|Local features only. No long jobs or multi-user workflows|
|87|Leaderboards|MISSING|Absent|Source inventory|Requires implementation and tests|
|88|Settings|PARTIAL|main.tsx/Dataset → main · runs/SQLite|workflow, audit, contract|Local features only. No long jobs or multi-user workflows|
|89|JSON export|PASS|Report → run JSON|audit exports, CSV parser|Browser print and UTF-8 samples only|
|90|CSV export|PASS|Report → run JSON|audit exports, CSV parser|Browser print and UTF-8 samples only|
|91|PDF export|PARTIAL|Report → run JSON|audit exports, CSV parser|Browser print and UTF-8 samples only|
|92|Markdown export|PARTIAL|Report → run JSON|audit exports, CSV parser|Browser print and UTF-8 samples only|
|93|Developer API|PARTIAL|main.tsx → main, provider · config/demo/runs/SQLite|contract, limits, audit|Local trust boundary. No fresh live calls|
|94|Privacy mode|PARTIAL|main.tsx → main, provider · config/demo/runs/SQLite|contract, limits, audit|Local trust boundary. No fresh live calls|
|95|Live mode|PARTIAL|main.tsx → main, provider · config/demo/runs/SQLite|contract, limits, audit|Local trust boundary. No fresh live calls|
|96|Demo mode|PASS|main.tsx → main, provider · config/demo/runs/SQLite|contract, limits, audit|Local trust boundary. No fresh live calls|
|97|Replay mode|PASS|main.tsx → main, provider · config/demo/runs/SQLite|contract, limits, audit|Local trust boundary. No fresh live calls|
|98|Backend startup|PASS|start/setup/test, Dockerfile, Compose, CI → main/SQLite|Windows isolated build, Compose, test.ps1|Hosted CI and public deployment unverified|
|99|Frontend startup|PASS|start/setup/test, Dockerfile, Compose, CI → main/SQLite|Windows isolated build, Compose, test.ps1|Hosted CI and public deployment unverified|
|100|Environment configuration|PASS|start/setup/test, Dockerfile, Compose, CI → main/SQLite|Windows isolated build, Compose, test.ps1|Hosted CI and public deployment unverified|
|101|Database initialization|PASS|start/setup/test, Dockerfile, Compose, CI → main/SQLite|Windows isolated build, Compose, test.ps1|Hosted CI and public deployment unverified|
|102|Database migrations|NOT APPLICABLE|start/setup/test, Dockerfile, Compose, CI → main/SQLite|Single CREATE IF NOT EXISTS table|Hosted CI and public deployment unverified|
|103|Background workers|PASS|start/setup/test, Dockerfile, Compose, CI → main/SQLite|Windows isolated build, Compose, test.ps1|Hosted CI and public deployment unverified|
|104|Docker build|PASS|start/setup/test, Dockerfile, Compose, CI → main/SQLite|Windows isolated build, Compose, test.ps1|Hosted CI and public deployment unverified|
|105|Docker Compose|PASS|start/setup/test, Dockerfile, Compose, CI → main/SQLite|Windows isolated build, Compose, test.ps1|Hosted CI and public deployment unverified|
|106|Windows setup scripts|PASS|start/setup/test, Dockerfile, Compose, CI → main/SQLite|Windows isolated build, Compose, test.ps1|Hosted CI and public deployment unverified|
|107|Windows startup scripts|PASS|start/setup/test, Dockerfile, Compose, CI → main/SQLite|Windows isolated build, Compose, test.ps1|Hosted CI and public deployment unverified|
|108|CI workflow|BLOCKED|start/setup/test, Dockerfile, Compose, CI → main/SQLite|Workflow read only|Hosted CI and public deployment unverified|
|109|Documentation|PARTIAL|start/setup/test, Dockerfile, Compose, CI → main/SQLite|Windows isolated build, Compose, test.ps1|Hosted CI and public deployment unverified|