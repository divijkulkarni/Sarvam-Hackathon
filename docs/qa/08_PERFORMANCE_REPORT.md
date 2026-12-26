# Bounded performance run

Windows 10.0.26100.4061, Python 3.14.7, Node 26.7.0, local SQLite and Edge. Run python -m backend.qa_perf. Sequential 8 s synthetic numerical clip, sample provider, clean plus 20/10/5 dB. No speaker population or live latency inference. Docker and coverage ran concurrently so times include contention.

|Jobs|Wall s|Python CPU s|Test process threads after batch|DB bytes cumulative|
|---:|---:|---:|---:|---:|
|1|0.543|0.391|2|12288|
|5|1.113|0.562|2|36864|
|10|2.616|1.094|2|77824|
|25|7.764|2.703|2|180224|

Before the expiry fix the identical harness ended with 43 threads. It now holds two. TestClient in the workload does not run ASGI lifespan. Under Uvicorn the app adds one cleanup thread. Process working set at end 82,505,728 bytes, not maximum. Two Uvicorn starts to persisted response 2.844 and 3.208 s. Mean decode 72.243 ms, inspection 73.116 ms, pink mix 30.833 ms, paired scoring 0.589 ms, history 5.842 ms, JSON serialization 0.365 ms. CPU excludes child FFmpeg. Earlier unloaded run was faster. No stable SLA implied.

Production Vite stage 622 ms in test.ps1. Page clock after navigation 122 ms, nine demo and return cycles about 2.05 s in one Edge pass. Browser heap, peak transient disk, full startup on cold caches and long soaks remain unmeasured.
