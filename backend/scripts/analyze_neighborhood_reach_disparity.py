#!/usr/bin/env python3
"""Measure between-neighborhood spread in reach, excluding missing assignments."""
import argparse
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def percentile(values, p):
    ordered = sorted(values)
    if not ordered:
        return 0.0
    position = (len(ordered) - 1) * p
    low, high = math.floor(position), math.ceil(position)
    if low == high:
        return ordered[low]
    fraction = position - low
    return ordered[low] * (1 - fraction) + ordered[high] * fraction


def distribution_metrics(values, weights):
    if not values or len(values) != len(weights) or sum(weights) <= 0:
        raise ValueError("Values and positive weights must have equal non-zero length.")
    mean = sum(values) / len(values)
    weighted_mean = sum(v * w for v, w in zip(values, weights)) / sum(weights)
    sd = math.sqrt(sum((v - mean) ** 2 for v in values) / len(values))
    weighted_sd = math.sqrt(sum(w * (v - weighted_mean) ** 2 for v, w in zip(values, weights)) / sum(weights))
    return {
        "unweighted_mean_pct": round(mean, 4), "unweighted_sd_pp": round(sd, 4),
        "weighted_mean_pct": round(weighted_mean, 4), "weighted_sd_pp": round(weighted_sd, 4),
        "min_pct": round(min(values), 4), "max_pct": round(max(values), 4),
        "range_pp": round(max(values) - min(values), 4),
        "p90_p10_pp": round(percentile(values, .9) - percentile(values, .1), 4),
    }


def analyze_rows(rows):
    grouped = {}
    for row in rows:
        if str(row.get("missing_assignment", "")).lower() in {"true", "1", "yes"}:
            continue
        grouped.setdefault(row["dataset"], []).append(row)
    output = []
    for dataset, group in sorted(grouped.items()):
        weights = [int(row["voters"]) for row in group]
        mes = distribution_metrics([float(r["mes_reach_pct"]) for r in group], weights)
        historical = distribution_metrics([float(r["historical_reach_pct"]) for r in group], weights)
        output.append({
            "dataset": dataset, "known_neighborhoods": len(group),
            "voters_in_known_neighborhoods": sum(weights),
            **{f"mes_{k}": v for k, v in mes.items()},
            **{f"historical_{k}": v for k, v in historical.items()},
            "unweighted_sd_reduction_pp": round(historical["unweighted_sd_pp"] - mes["unweighted_sd_pp"], 4),
            "weighted_sd_reduction_pp": round(historical["weighted_sd_pp"] - mes["weighted_sd_pp"], 4),
            "range_reduction_pp": round(historical["range_pp"] - mes["range_pp"], 4),
            "p90_p10_reduction_pp": round(historical["p90_p10_pp"] - mes["p90_p10_pp"], 4),
        })
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "benchmarks")
    args = parser.parse_args()
    with args.input.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    summary = analyze_rows(rows)
    out = args.output_dir
    out.mkdir(parents=True, exist_ok=True)
    with (out / "neighborhood_reach_disparity.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(summary[0]))
        writer.writeheader()
        writer.writerows(summary)
    lines = [
        "# Verteilung der Wählerreichweite zwischen Stadtteilen", "",
        "Fehlende Stadtteilzuordnungen werden ausgeschlossen. Die Kennzahlen beschreiben die Streuung der Reichweiten in 18 bekannten Stadtteilen, nicht die soziale oder tatsächliche Nutzenverteilung.", "",
        "| Datensatz | Stadtteile | MES SD | historisch SD | SD-Reduktion | MES Spannweite | historisch | Reduktion | MES P90-P10 | historisch | Reduktion |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in summary:
        lines.append(f"| {r['dataset']} | {r['known_neighborhoods']} | {r['mes_unweighted_sd_pp']:.2f} pp | {r['historical_unweighted_sd_pp']:.2f} pp | {r['unweighted_sd_reduction_pp']:+.2f} pp | {r['mes_range_pp']:.2f} pp | {r['historical_range_pp']:.2f} pp | {r['range_reduction_pp']:+.2f} pp | {r['mes_p90_p10_pp']:.2f} pp | {r['historical_p90_p10_pp']:.2f} pp | {r['p90_p10_reduction_pp']:+.2f} pp |")
    lines += ["", "## Gewichtete Streuung", "", "| Datensatz | MES gewichtete SD | historisch gewichtete SD | Reduktion |", "|---|---:|---:|---:|"]
    for r in summary:
        lines.append(f"| {r['dataset']} | {r['mes_weighted_sd_pp']:.2f} pp | {r['historical_weighted_sd_pp']:.2f} pp | {r['weighted_sd_reduction_pp']:+.2f} pp |")
    lines += ["", "## Grenzen", "", "- Die Verringerung der Streuung ist moderat und kein Fairnessbeweis.", "- Die fehlenden Online-Zuordnungen werden separat im Assignment-Audit behandelt.", "- Stadtteile sind die einzige hier verfügbare Gruppenvariable; Aussagen über Alter, Einkommen oder soziale Lage sind nicht möglich.", "", "## Reproduktion", "", "```bash", "PYTHONPATH=. python scripts/analyze_neighborhood_reach_disparity.py benchmarks/neighborhood_reach_recomputed.csv", "```"]
    (out / "neighborhood_reach_disparity.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Datasets summarized: {len(summary)}")


if __name__ == "__main__":
    main()
