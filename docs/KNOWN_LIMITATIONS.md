# Known limitations

[Home](../README.md) · [Timeline](DEVELOPMENT_JOURNEY.md) · [Decisions](ENGINEERING_DECISIONS.md) · [Results](BENCHMARK_RESULTS.md) · [Issues](ISSUE_HISTORY.md)

| Boundary | Consequence | Responsible use |
| --- | --- | --- |
| Reference quality | A copied hypothesis or unverified reference can hide errors. | Compare with audio and use independent bilingual annotation before claiming accuracy. |
| Script, morphology and spelling | Literal edit rates penalize script switches. Loanwords, informal vowels and unfamiliar suffixes can remain unresolved. | Inspect both texts, the selected method and uncertainty. Do not infer meaning from phonetic similarity. |
| Protected fields | Negation, command scope, weekdays, ambiguous time expressions, decimals and medical vocabulary have partial coverage. Written precision can change without changing value. | Review values, units and intent manually. Zero flags cannot certify safety. |
| Translation | A fluent translation can use different words from the source. The final export lacked a reference. | Have a bilingual reviewer assess adequacy and omissions. |
| Statistical evidence | Development fixtures, synthetic labels, correlated variants and overlap limit generalization. Dakshina has no matched negative class here. | Report denominators, abstentions and false decisions together. Revalidate before extending languages or thresholds. |
| Stress tests | A single noise sweep cannot characterize speakers, devices or real environments. | Repeat with different speakers and conditions. Report missing trials and no-crossing outcomes. |
| Providers | Rate limits, malformed output and ambiguous projections can interrupt optional review. Repeated Groq decisions remain insufficiently verified. | Preserve prior local results and distinguish missing evidence from disagreement. |
| Deployment | A single local process keeps active jobs in memory. SQLite stores completed history. Stopping the process can lose in-flight work. | Use loopback for a supervised demo. Shared hosting and fault tolerance have not been validated. |
| Privacy | Audio leaves the machine in Live mode. Optional text assistance sends both texts. JSON exports may retain text when history retention is off. | Obtain consent, use neutral labels and review exports before sharing. CSV and Markdown are summaries. |
| Reproduction | The optional model requires matching artifacts. Old reports may use prior tokenization, risk and grouping rules. | Record the policy and model revision. Avoid pooling scores across versions. |

The strongest supported claim is that the frozen application executed the recorded workflows and surfaced reviewable differences under those conditions. Independent semantic validation and representative natural-speech testing remain open.

## Public source edition

The full historical freeze included additional regression examples. The public files omit three test modules and two working notes to avoid distributing unverified transcripts. The backend and frontend runtime sources are unchanged. The 827 checks describe the earlier complete freeze. The separate IndicXlit integration suite is excluded. Historical commands and links in older engineering reports may refer to unavailable private files. Use the current README and RELEASE_FILES.txt for this edition.
