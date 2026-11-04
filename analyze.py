"""Charts and annual summaries for the Armagh weather dataset."""
from __future__ import annotations

import calendar
import csv
import html
import json
import re
from collections import defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
METRICS = ("tmax", "tmin", "af", "rain", "sun")


def reading(token: str) -> tuple[float | None, str]:
    if token == "---":
        return None, "missing"
    if not re.fullmatch(r"-?\d+(?:\.\d+)?[*#]*", token):
        raise ValueError(f"Unrecognised measurement: {token!r}")
    flags = ";".join(label for marker, label in (("*", "estimated"), ("#", "kipp_zonen")) if marker in token)
    return float(token.rstrip("*#")), flags


def parse(text: str) -> list[dict]:
    records, seen = [], set()
    for line in text.splitlines():
        parts = line.split()
        if not parts or not re.fullmatch(r"\d{4}", parts[0]):
            continue
        if len(parts) < 7:
            raise ValueError(f"Incomplete row: {line}")
        year, month = int(parts[0]), int(parts[1])
        if month not in range(1, 13) or (year, month) in seen:
            raise ValueError(f"Invalid or duplicate month: {year}-{month}")
        seen.add((year, month))
        row = {"year": year, "month": month}
        for metric, token in zip(METRICS, parts[2:7]):
            value, flags = reading(token)
            row[metric], row[f"{metric}_flags"] = value, flags
        row["provisional"] = "Provisional" in parts[7:]
        records.append(row)
    if not records:
        raise ValueError("No monthly observations found")
    return sorted(records, key=lambda r: (r["year"], r["month"]))


def annual(records: list[dict]) -> list[dict]:
    groups = defaultdict(list)
    for row in records:
        groups[row["year"]].append(row)
    results = []
    for year, rows in sorted(groups.items()):
        item = {"year": year}
        for metric in METRICS:
            values = [row[metric] for row in rows if row[metric] is not None]
            item[f"{metric}_months"] = len(values)
            # Only complete years enter the annual plots. Monthly means are
            # weighted by days; totals are additive, never averaged.
            if len(values) != 12:
                item[metric] = None
            elif metric in ("tmax", "tmin"):
                days = sum(calendar.monthrange(year, r["month"])[1] for r in rows)
                item[metric] = sum(r[metric] * calendar.monthrange(year, r["month"])[1] for r in rows) / days
            else:
                item[metric] = sum(values)
        item["provisional_months"] = sum(r["provisional"] for r in rows)
        results.append(item)
    return results


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def build() -> dict:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    records = parse((ROOT / "data/armaghdata.txt").read_text(encoding="utf-8-sig"))
    yearly = annual(records)
    out = ROOT / "reports"
    out.mkdir(exist_ok=True)
    write_csv(out / "monthly.csv", records)
    write_csv(out / "annual.csv", yearly)
    summary = {
        "first_month": f'{records[0]["year"]}-{records[0]["month"]:02}',
        "last_month": f'{records[-1]["year"]}-{records[-1]["month"]:02}',
        "monthly_records": len(records),
        "missing": {m: sum(r[m] is None for r in records) for m in METRICS},
        "estimated": {m: sum("estimated" in r[m + "_flags"] for r in records) for m in METRICS},
        "complete_years": {m: sum(r[m] is not None for r in yearly) for m in METRICS},
        "provisional_months": sum(r["provisional"] for r in records),
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "bold"})
    fig, axes = plt.subplots(2, 2, figsize=(13, 8), layout="constrained")
    years = [r["year"] for r in yearly]
    def values(metric):
        return [r[metric] if r[metric] is not None else np.nan for r in yearly]
    axes[0, 0].plot(years, values("tmax"), color="#c45a24", label="Daily maximum")
    axes[0, 0].plot(years, values("tmin"), color="#237c9c", label="Daily minimum")
    axes[0, 0].set(title="Annual mean temperature", ylabel="°C (weighted by days)")
    axes[0, 0].legend(frameon=False)
    for ax, metric, title, unit, colour in [
        (axes[0, 1], "rain", "Annual rainfall", "mm", "#237c9c"),
        (axes[1, 0], "sun", "Annual sunshine", "hours", "#c48b20"),
        (axes[1, 1], "af", "Annual air frost", "days", "#647897"),
    ]:
        ax.plot(years, values(metric), color=colour, linewidth=1.2)
        ax.set(title=title, ylabel=unit)
    for ax in axes.flat:
        ax.grid(axis="y", alpha=.18)
        ax.set_xlabel("Year")
    fig.suptitle("Armagh Observatory: weather records, 1853 to 2021", fontsize=17, fontweight="bold")
    fig.savefig(out / "overview.png", dpi=160)
    fig.savefig(out / "overview.svg")
    plt.close(fig)
    labels = {"tmax": "Maximum temperature", "tmin": "Minimum temperature", "af": "Air frost", "rain": "Rainfall", "sun": "Sunshine"}
    rows = "".join(f'<tr><th>{labels[m]}</th><td>{summary["missing"][m]:,}</td><td>{summary["estimated"][m]:,}</td><td>{summary["complete_years"][m]}</td></tr>' for m in METRICS)
    page = f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Armagh weather analysis | Jamie Parr</title><style>
body{{margin:0;background:#f7f8fa;color:#172c39;font:17px/1.6 system-ui,sans-serif}}main{{max-width:1100px;margin:auto;padding:48px 24px}}h1{{font-size:clamp(30px,5vw,48px);line-height:1.1}}h2{{margin-top:36px}}p{{max-width:80ch}}a{{color:#155e79}}img{{width:100%;height:auto;background:white;border:1px solid #dce3e8}}table{{border-collapse:collapse;width:100%;background:white}}th,td{{padding:10px 14px;text-align:left;border-bottom:1px solid #dce3e8}}.lead{{font-size:21px}}.meta{{color:#526775}}nav{{display:flex;gap:20px;flex-wrap:wrap}}@media(max-width:600px){{main{{padding:28px 16px}}th,td{{font-size:13px;padding:8px}}}}
</style><main><p class="meta">Jamie Parr · Armagh weather analysis</p>
<h1>Armagh weather analysis</h1><p class="lead">{len(records):,} monthly records covering {summary["first_month"]} to {summary["last_month"]}.</p>
<p>Temperature, rainfall, sunshine and frost records, analysed in Excel and Python. Missing readings stay blank in the CSV files. Estimated and provisional readings are marked.</p>
<nav aria-label="Project files"><a href="https://github.com/JamieP-205/armagh-weather-analysis">Source code and project notes</a><a href="../workbook/armagh-analysis.xlsx">Excel coursework workbook</a><a href="monthly.csv">Monthly CSV</a><a href="annual.csv">Annual CSV</a></nav>
<h2>Annual observations</h2><img src="overview.svg" alt="Four time-series charts showing Armagh annual mean temperatures, total rainfall, sunshine hours and frost days from 1853 to 2021, with gaps for incomplete years.">
<p class="meta">Annual values require all 12 months. Temperature means are weighted by calendar days. Gaps indicate unavailable annual values. Estimated and provisional readings remain included and are flagged in the CSV.</p>
<h2>Data coverage</h2><p>Missing values are not zero. The archive contains {summary["provisional_months"]} provisional months. The charts use the data saved for the coursework.</p>
<table><caption>Available observations for each weather measure</caption><thead><tr><th scope="col">Measure</th><th scope="col">Missing months</th><th scope="col">Estimated months</th><th scope="col">Complete years</th></tr></thead><tbody>{rows}</tbody></table>
<h2>About the project</h2><p>The Excel workbook uses zero for missing readings. The Python analysis keeps them as missing and only calculates an annual value when all twelve months are available. This means the results differ where data is missing. See the project notes for the calculation rules.</p>
<p>Data source: <a href="https://www.metoffice.gov.uk/research/climate/maps-and-data/historic-station-data">Met Office historic station data</a>, Armagh. The repository uses the saved coursework snapshot, not the latest observations.</p></main></html>'''
    (out / "index.html").write_text(page, encoding="utf-8")
    return summary


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
