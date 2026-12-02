#!/usr/bin/env python3
"""Evaluate MES+ADD1U approval-edge coverage by dataset and project quartile."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path

from app.services.mes_add1u import run_mes_add1u
from scripts.benchmark_order_robustness import parse_pabulib

ROOT = Path(__file__).resolve().parents[2]


def assign_quartiles(rows, field, output_field):
    ordered = sorted(rows, key=lambda row: (row[field], row["project_id"]))
    for index, row in enumerate(ordered):
        row[output_field] = f"Q{min(4, index * 4 // len(ordered) + 1)}"
    return rows


def summarize_groups(rows, dimension):
    groups = defaultdict(list)
    for row in rows:
        groups[row[f"{dimension}_quartile"]].append(row)
    result = []
    for quartile in ("Q1", "Q2", "Q3", "Q4"):
        group = groups.get(quartile, [])
        if not group:
            continue
        total_edges = sum(row["supporters"] for row in group)
        selected_edges = sum(row["supporters"] for row in group if row["selected"])
        selected_count = sum(row["selected"] for row in group)
        result.append({
            "dimension": dimension, "quartile": quartile, "project_count": len(group),
            "selected_project_count": selected_count,
            "selection_rate_pct": round(100 * selected_count / len(group), 4),
            "approval_edges": total_edges, "selected_approval_edges": selected_edges,
            "edge_coverage_pct": round(100 * selected_edges / total_edges, 4) if total_edges else 0.0,
            "mean_supporters": round(total_edges / len(group), 2),
        })
    return result


def analyze_dataset(path):
    voters, projects, approvals, budget = parse_pabulib(path)
    result = run_mes_add1u(voters, projects, approvals, budget)
    selected = set(result.selected_project_ids)
    detail = []
    for project in projects:
        supporters = len(approvals.get(project.project_id, []))
        detail.append({
            "dataset": path.stem, "project_id": project.project_id, "cost": project.cost,
            "supporters": supporters, "selected": project.project_id in selected,
            "selection_order": result.selected_project_ids.index(project.project_id) + 1 if project.project_id in selected else "",
            "selected_by": next((row["selected_by"] for row in result.projects if row["project_id"] == project.project_id), ""),
        })
    assign_quartiles(detail, "supporters", "support_quartile")
    assign_quartiles(detail, "cost", "cost_quartile")
    total_edges = sum(row["supporters"] for row in detail)
    selected_edges = sum(row["supporters"] for row in detail if row["selected"])
    overall = {
        "dataset": path.stem, "voters": len(voters), "projects": len(projects),
        "selected_projects": len(selected), "budget": budget, "budget_used": result.total_cost,
        "budget_utilization_pct": round(result.budget_utilization_pct, 4),
        "approval_edges": total_edges, "selected_approval_edges": selected_edges,
        "edge_coverage_pct": round(100 * selected_edges / total_edges, 4) if total_edges else 0.0,
        "voters_reached": result.voters_reached, "voter_reach_pct": round(result.voter_reach_pct, 4),
        "top_10_project_edge_share_pct": round(100 * sum(sorted((r["supporters"] for r in detail), reverse=True)[:10]) / total_edges, 4) if total_edges else 0.0,
    }
    groups = []
    for dimension in ("support", "cost"):
        for row in summarize_groups(detail, dimension):
            row["dataset"] = path.stem
            groups.append(row)
    return overall, detail, groups


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "benchmarks")
    args = parser.parse_args()
    overall_rows, detail_rows, group_rows = [], [], []
    for path in args.files:
        overall, detail, groups = analyze_dataset(path)
        overall_rows.append(overall)
        detail_rows.extend(detail)
        group_rows.extend(groups)
    out = args.output_dir
    write_csv(out / "approval_edge_coverage_overall.csv", overall_rows)
    write_csv(out / "approval_edge_coverage_projects.csv", detail_rows)
    write_csv(out / "approval_edge_coverage_groups.csv", group_rows)

    report = [
        "# Zustimmungs-Kantenabdeckung – Projekt- und Quartilsanalyse", "",
        "Quartile werden innerhalb jedes Datensatzes nach Unterstützerzahl bzw. Projektkosten sortiert; bei gleichen Werten entscheidet die Projekt-ID stabil.", "",
        "| Datensatz | Projekte | Ausgewählt | Kanten | Ausgewählte Kanten | Kantenabdeckung | Reichweite | Top-10-Kantenanteil |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in overall_rows:
        report.append(f"| {row['dataset']} | {row['projects']} | {row['selected_projects']} | {row['approval_edges']} | {row['selected_approval_edges']} | {row['edge_coverage_pct']:.2f} % | {row['voter_reach_pct']:.2f} % | {row['top_10_project_edge_share_pct']:.2f} % |")
    for dimension, title in (("support", "Nach Unterstützerquartilen"), ("cost", "Nach Kostenquartilen")):
        report += ["", f"## {title}", "", "| Datensatz | Quartil | Projekte | Ausgewählt | Auswahlrate | Kantenabdeckung |", "|---|---|---:|---:|---:|---:|"]
        for row in group_rows:
            if row["dimension"] == dimension:
                report.append(f"| {row['dataset']} | {row['quartile']} | {row['project_count']} | {row['selected_project_count']} | {row['selection_rate_pct']:.2f} % | {row['edge_coverage_pct']:.2f} % |")
    report += ["", "## Grenzen", "", "- Kantenabdeckung ist nicht dasselbe wie Wählerreichweite.", "- Quartile sind relative Ranggruppen je Datensatz, keine sozialen oder räumlichen Gruppen.", "- Die Ergebnisse sind deskriptiv und beweisen keine normative Fairness.", "", "## Reproduktion", "", "```bash", "PYTHONPATH=. python scripts/analyze_approval_edge_coverage.py /path/to/Poland_Warszawa_2021.pb /path/to/Poland_Warszawa_2023.pb /path/to/Netherlands_Amsterdam_2022_West.pb", "```", "", "Der Runner erzeugt die Gesamt-, Projekt- und Quartils-CSV-Dateien im Ausgabeordner."]
    (out / "approval_edge_coverage.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"Datasets: {len(overall_rows)}; projects: {len(detail_rows)}; group rows: {len(group_rows)}")


if __name__ == "__main__":
    main()
