from __future__ import annotations

import time

from csv_profiler.io import read_csv_rows
from csv_profiler.profile import basic_profile
from csv_profiler.render import write_json, write_markdown


def main() -> None:
    t0 = time.perf_counter()
    rows = read_csv_rows("data/sample.csv")
    report = basic_profile(rows)
    report["timing_ms"] = (time.perf_counter() - t0) * 1000.0
    write_json(report, "outputs/report.json")
    write_markdown(report, "outputs/report.md")
    print("Wrote outputs/report.json and outputs/report.md")


if __name__ == "__main__":
    main()
