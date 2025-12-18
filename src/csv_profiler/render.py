from __future__ import annotations

import json
from pathlib import Path


def render_markdown(report: dict) -> str:
    lines: list[str] = []

    lines.append("# CSV Profiling Report\n")

    file_path = report.get("file")
    if file_path:
        lines.append(f"**File:** `{file_path}`\n")

    summary = report.get("summary", {})
    n_rows = int(summary.get("rows", 0))
    n_cols = int(summary.get("columns", 0))

    lines.append("## Summary")
    lines.append(f"- Rows: {n_rows}")
    lines.append(f"- Columns: {n_cols}")

    if "timing_ms" in report:
        lines.append(f"- timing_ms: {report['timing_ms']:.3f}")
    lines.append("")

    cols = report.get("columns", {})

    lines.append("## Columns (table)")
    lines.append("| Column | Type | Missing | Missing % | Unique |")
    lines.append("|---|---|---:|---:|---:|")

    for name, c in cols.items():
        c_type = c.get("type", "text")
        missing = int(c.get("missing", 0))
        unique = int(c.get("unique", 0))
        missing_pct = (missing / n_rows * 100.0) if n_rows else 0.0
        lines.append(f"| `{name}` | {c_type} | {missing} | {missing_pct:.2f}% | {unique} |")

    lines.append("")
    lines.append("## Column details")

    for name, c in cols.items():
        c_type = c.get("type", "text")
        lines.append(f"### `{name}` ({c_type})")

        if c_type == "number":
            if "min" in c:
                lines.append(f"- min: {c['min']}")
            if "max" in c:
                lines.append(f"- max: {c['max']}")
            if "mean" in c:
                lines.append(f"- mean: {c['mean']}")
        else:
            top = c.get("top", [])
            if top:
                lines.append("- top values:")
                for item in top:
                    lines.append(f"  - `{item.get('value')}`: {item.get('count')}")
        lines.append("")

    lines.append("## Notes")
    lines.append("- Missing values are: `''`, `na`, `n/a`, `null`, `none`, `nan` (case-insensitive)")
    lines.append("")

    return "\n".join(lines)


def write_json(report: dict, path: str | Path) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")


def write_markdown(report: dict, path: str | Path) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(render_markdown(report), encoding="utf-8")


def render_markdown(report: dict) -> str:
    def normalize(r: dict) -> tuple[int, int, list[dict]]:
        if "n_rows" in r and "n_cols" in r and "columns" in r:
            n_rows = int(r.get("n_rows", 0) or 0)
            n_cols = int(r.get("n_cols", 0) or 0)
            cols = r.get("columns", [])
            if isinstance(cols, dict):
                tmp = []
                for name, p in cols.items():
                    item = {"name": name}
                    if isinstance(p, dict):
                        item.update(p)
                    missing = item.get("missing", 0) or 0
                    item["missing_pct"] = (100.0 * float(missing) / n_rows) if n_rows else 0.0
                    tmp.append(item)
                cols = tmp
            return n_rows, n_cols, list(cols)

        summary = r.get("summary", {}) or {}
        n_rows = int(summary.get("rows", 0) or 0)
        n_cols = int(summary.get("columns", 0) or 0)

        cols_dict = r.get("columns", {}) or {}
        cols_list = []
        if isinstance(cols_dict, dict):
            for name, p in cols_dict.items():
                item = {"name": name}
                if isinstance(p, dict):
                    item.update(p)
                missing = item.get("missing", 0) or 0
                item["missing_pct"] = (100.0 * float(missing) / n_rows) if n_rows else 0.0
                cols_list.append(item)
        elif isinstance(cols_dict, list):
            cols_list = cols_dict

        if not n_cols:
            n_cols = len(cols_list)
        return n_rows, n_cols, cols_list

    n_rows, n_cols, cols_list = normalize(report)

    lines: list[str] = []
    lines.append("# CSV Profiling Report")
    lines.append("")
    lines.append("## Summary")
    lines.append(f"- Rows: {n_rows}")
    lines.append(f"- Columns: {n_cols}")
    lines.append("")
    lines.append("## Columns (table)")
    lines.append("| Column | Type | Missing | Missing % | Unique |")
    lines.append("|---|---|---:|---:|---:|")

    for c in cols_list:
        name = c.get("name", "")
        ctype = c.get("type", "")
        missing = c.get("missing", 0) or 0
        missing_pct = c.get("missing_pct", (100.0 * float(missing) / n_rows if n_rows else 0.0))
        unique = c.get("unique", 0) or 0
        lines.append(f"| `{name}` | {ctype} | {missing} | {missing_pct:.2f}% | {unique} |")

    lines.append("")
    lines.append("## Column details")

    for c in cols_list:
        name = c.get("name", "")
        ctype = c.get("type", "")
        lines.append(f"### `{name}` ({ctype})")

        if ctype == "number":
            if "min" in c:
                lines.append(f"- min: {c.get('min')}")
            if "max" in c:
                lines.append(f"- max: {c.get('max')}")
            if "mean" in c:
                lines.append(f"- mean: {c.get('mean')}")
        else:
            top = c.get("top")
            if isinstance(top, list) and top:
                lines.append("- top values:")
                for item in top:
                    if isinstance(item, dict):
                        v = item.get("value")
                        cnt = item.get("count")
                        lines.append(f"  - `{v}`: {cnt}")

        lines.append("")

    return "\n".join(lines)


def render_markdown(report: dict) -> str:
    def normalize(r: dict) -> tuple[int, int, list[dict]]:
        if "n_rows" in r and "n_cols" in r and "columns" in r:
            n_rows = int(r.get("n_rows", 0) or 0)
            n_cols = int(r.get("n_cols", 0) or 0)
            cols = r.get("columns", [])
            if isinstance(cols, dict):
                tmp = []
                for name, p in cols.items():
                    item = {"name": name}
                    if isinstance(p, dict):
                        item.update(p)
                    missing = item.get("missing", 0) or 0
                    item["missing_pct"] = (100.0 * float(missing) / n_rows) if n_rows else 0.0
                    tmp.append(item)
                cols = tmp
            return n_rows, n_cols, list(cols)

        summary = r.get("summary", {}) or {}
        n_rows = int(summary.get("rows", 0) or 0)
        n_cols = int(summary.get("columns", 0) or 0)

        cols_dict = r.get("columns", {}) or {}
        cols_list = []
        if isinstance(cols_dict, dict):
            for name, p in cols_dict.items():
                item = {"name": name}
                if isinstance(p, dict):
                    item.update(p)
                missing = item.get("missing", 0) or 0
                item["missing_pct"] = (100.0 * float(missing) / n_rows) if n_rows else 0.0
                cols_list.append(item)
        elif isinstance(cols_dict, list):
            cols_list = cols_dict

        if not n_cols:
            n_cols = len(cols_list)
        return n_rows, n_cols, cols_list

    n_rows, n_cols, cols_list = normalize(report)

    lines: list[str] = []
    lines.append("# CSV Profiling Report")
    lines.append("")
    lines.append("## Summary")
    lines.append(f"- Rows: {n_rows}")
    lines.append(f"- Columns: {n_cols}")
    lines.append("")
    lines.append("## Columns (table)")
    lines.append("| Column | Type | Missing | Missing % | Unique |")
    lines.append("|---|---|---:|---:|---:|")

    for c in cols_list:
        name = c.get("name", "")
        ctype = c.get("type", "")
        missing = c.get("missing", 0) or 0
        missing_pct = c.get("missing_pct", (100.0 * float(missing) / n_rows if n_rows else 0.0))
        unique = c.get("unique", 0) or 0
        lines.append(f"| `{name}` | {ctype} | {missing} | {missing_pct:.2f}% | {unique} |")

    lines.append("")
    lines.append("## Column details")

    for c in cols_list:
        name = c.get("name", "")
        ctype = c.get("type", "")
        lines.append(f"### `{name}` ({ctype})")

        if ctype == "number":
            if "min" in c:
                lines.append(f"- min: {c.get('min')}")
            if "max" in c:
                lines.append(f"- max: {c.get('max')}")
            if "mean" in c:
                lines.append(f"- mean: {c.get('mean')}")
        else:
            top = c.get("top")
            if isinstance(top, list) and top:
                lines.append("- top values:")
                for item in top:
                    if isinstance(item, dict):
                        v = item.get("value")
                        cnt = item.get("count")
                        lines.append(f"  - `{v}`: {cnt}")

        lines.append("")

    return "\n".join(lines)
