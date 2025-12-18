from __future__ import annotations

from collections import Counter
from typing import Iterable

MISSING = {"", "na", "n/a", "null", "none", "nan"}


def is_missing(value: str | None) -> bool:
    if value is None:
        return True
    return value.strip().casefold() in MISSING


def try_float(value: str) -> float | None:
    try:
        return float(value)
    except ValueError:
        return None


def infer_type(values: Iterable[str]) -> str:
    seen_any = False
    for v in values:
        if is_missing(v):
            continue
        seen_any = True
        if try_float(v) is None:
            return "text"
    return "number" if seen_any else "text"


def basic_profile(rows: list[dict[str, str]]) -> dict:
    if not rows:
        return {"summary": {"rows": 0, "columns": 0}, "columns": {}}

    col_names = list(rows[0].keys())
    n_rows = len(rows)

    cols: dict[str, dict] = {}

    for name in col_names:
        raw_values = [(r.get(name) or "").strip() for r in rows]

        missing = sum(1 for v in raw_values if is_missing(v))
        non_missing = [v for v in raw_values if not is_missing(v)]

        col_type = infer_type(raw_values)

        col: dict = {
            "type": col_type,
            "missing": missing,
            "unique": len(set(non_missing)),
        }

        if col_type == "number":
            nums: list[float] = []
            for v in non_missing:
                f = try_float(v)
                if f is not None:
                    nums.append(f)

            col["min"] = min(nums) if nums else None
            col["max"] = max(nums) if nums else None
            col["mean"] = (sum(nums) / len(nums)) if nums else None
        else:
            counts = Counter(non_missing)
            col["top"] = [{"value": v, "count": c} for v, c in counts.most_common(5)]

        cols[name] = col

    return {
        "summary": {"rows": n_rows, "columns": len(col_names)},
        "columns": cols,
    }
