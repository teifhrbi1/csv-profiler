from __future__ import annotations

from csv_profiler.profile import basic_profile


def profile_rows(rows: list[dict[str, str]]) -> dict:
    report = basic_profile(rows)
    report["n_rows"] = report.get("summary", {}).get("rows", len(rows))
    report["n_cols"] = report.get("summary", {}).get("columns", (len(rows[0]) if rows else 0))
    return report
