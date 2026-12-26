# Defect and repair register

All paths relative to repository. Browser sources in frontend/src. Each evidence reference identifies the regression method or inspection. Line numbers approximate after formatting.

|ID|Severity|Location|Before and impact|Repair and verification|
|---|---|---|---|---|
|01|P1|backend/audio.py inspect|Duplicate stereo channels at four rates read RMS .080 instead of .05657, distorting levels|Bound rematrix gain. All eight test_pcm combinations pass|
|02|P1|backend/metrics.py risks 59|7 PM vs AM, three vs thirty, kg vs g, month and sign changes went unflagged|Protect signs and check selected quantity/unit/time terms. test_field passes. Heuristic only|
|03|P1|backend/metrics.py boundary 112, Report.tsx 246|First failure hid later recovery and gaps|Preserve missing and recovered labels, show uncertainty. Six test_boundary cases|
|04|P2|backend/metrics.py 136–156|Relative delta missing, invalid durations unsafe, early rounding|Finite inputs, defined zero policy and separate percentage-point subtraction. test_rates and original test_stats. Intermediate binary subtraction yielded 9.999999999999998, fixed without relaxing the assertion|
|05|P2|backend/main.py decode 118, create 252|Reversed, short and out-of-bounds trim returned 200. Slow clips could exceed limit mid-run|Validate before work. test_trim, test_invalid_speed, browser trim|
|06|P1|backend/provider.py 34,76|Text truthiness accepted for approval. Invalid limits could fail startup or evade comparisons|Strict boolean, finite positive limits, disable Live on invalid limits. test_bounds, test_config|
|07|P1|backend/main.py 342, main.tsx 903|Missing DELETE reported success. Cancel arriving after completion could delete history|Separate cancel endpoint with late no-op, missing deletion 404. test_routes, test_expiry_cancel|
|08|P1|main.tsx run 348–359|Poll failure rendered incomplete report and lost visible error|Discard incomplete view, recover through history. Interrupted poll browser test|
|09|P2|main.tsx 406, Dataset.tsx, Report.tsx 7|Home labeled Live, CSV omitted source, settings could relabel previous results|Explicit sample and dataset provenance, source in CSV. Source switch and export tests|
|10|P2|backend/main.py lifetime, execute 157|One timer per completed job accumulated 43 threads|One lifespan worker, bounded purge. qa_perf, expiry test|
|11|P2|main.tsx preview 216,714|Old preview remained after configuration changed|Revoke audio URL and invalidate pending responses. Stress preview test|
|12|P2|Report.tsx 132,164, backend/main.py execute|Failed/unscored entries could look like zero risks. All failures marked partial. Incompatible comparisons possible|Unavailable marker, failed state, complete version/mode matching. test_recovery, test_unscored, browser retest. Exhaustive UI permutations pending|
|13|P2|start.ps1, docker-compose.yml|Local server occupied 8765, Compose failed to bind|Optional Port and VOICE_PORT. Tested 18767 and 18766, including duplicate startup|
|14|P3|frontend/playwright.config.ts, workflow.spec.ts|Tests reused history and wrote documentation screenshots|Per-process test DB and ignored QA screenshots. Repeated Edge passes|

Harness notes. A premature baseline run was repeated after pip finished. The CER test selector initially matched the table heading and the control. Selecting the button by role fixed the test without changing its assertion. No original test removed. No outstanding reproduced blocker in the covered offline demo. Remaining risks are listed in 10.
