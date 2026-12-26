"""Local CPU microbenchmarks using the existing public test inputs only."""

import json
import os
import platform
import tracemalloc
from concurrent.futures import ThreadPoolExecutor
from statistics import median
from time import perf_counter

from . import study, validation, xlit
from .metrics import normalize, score
from .multilingual import analyze


def bench(fn, n=30):
    samples = []
    for _ in range(n):
        start = perf_counter()
        fn()
        samples.append((perf_counter() - start) * 1000)
    return round(median(samples), 4)


def main():
    data = validation.Fixtures.model_validate_json(
        (study.DOCS / "v8-fixtures.json").read_bytes()
    )
    a, b = "kal ५ mg medicine lena", "कल 5 mg medicine लेना"

    def legacy():
        score(normalize(a), normalize(b))
        score(normalize(a), normalize(b))
        normalize(a)
        normalize(b)

    def reuse():
        x, y = normalize(a), normalize(b)
        score(x, y)

    print(
        platform.system(),
        platform.python_version(),
        platform.processor(),
        os.cpu_count(),
        "logical CPUs",
    )
    print(
        "ms medians",
        dict(
            strict=bench(lambda: score(a, b)),
            normalizePair=bench(lambda: (normalize(a), normalize(b))),
            duplicate=bench(legacy),
            reuse=bench(reuse),
            longScore=bench(lambda: score(a * 120, b * 120), 10),
        ),
    )
    if xlit.ready():

        def fn():
            return xlit.propose("medicine", "hi", False)

        print(
            "cold ms", bench(fn, 1), "warm ms", bench(fn, 10), xlit.session.cache_info()
        )

    def cross():
        return analyze(a, b, language="hi-IN", diagnostics=True)

    print("cross ms", bench(cross, 10))
    start = perf_counter()
    rows = [validation.evaluate(c) for c in data.cases]
    print(
        "52 rows/s",
        round(len(rows) / (perf_counter() - start), 2),
        xlit.session.cache_info(),
    )
    with ThreadPoolExecutor(4) as pool:
        start = perf_counter()
        outcomes = list(pool.map(lambda _: cross(), range(12)))
        print(
            "12 comparisons 4 threads ms",
            round(1000 * (perf_counter() - start), 2),
            "identical",
            all(x == outcomes[0] for x in outcomes),
        )
    tracemalloc.start()
    report = study.report(
        study.Study.model_validate_json(
            (study.DOCS / "v9-development.json").read_bytes()
        )
    )
    print(
        "study peak Python bytes",
        tracemalloc.get_traced_memory()[1],
        "report bytes",
        len(json.dumps(report).encode()),
    )
    tracemalloc.stop()


if __name__ == "__main__":
    main()
