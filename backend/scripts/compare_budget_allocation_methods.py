#!/usr/bin/env python3
"""Compare MES+ADD1U with greedy, historical, and random budget baselines."""
import argparse
import csv
import random
from pathlib import Path
from app.services.mes_add1u import ProjectInput, run_mes_add1u
from scripts.audit_neighborhood_assignments import read_pabulib_sections

ROOT = Path(__file__).resolve().parents[2]


def allocation_metrics(voters, projects, approvals, selected_ids, budget):
    selected = set(selected_ids)
    costs = {p.project_id: p.cost for p in projects}
    spent = sum(costs[pid] for pid in selected)
    total_edges = sum(len(set(ids)) for ids in approvals.values())
    selected_edges = sum(len(set(approvals.get(pid, []))) for pid in selected)
    reached = set()
    for pid in selected:
        reached.update(approvals.get(pid, []))
    return {
        "project_count": len(selected), "budget_used": spent,
        "budget_utilization_pct": round(100 * spent / budget, 4) if budget else 0,
        "voters_reached": len(reached),
        "voter_reach_pct": round(100 * len(reached) / len(voters), 4) if voters else 0,
        "approval_edges_selected": selected_edges,
        "approval_edge_coverage_pct": round(100 * selected_edges / total_edges, 4) if total_edges else 0,
        "selected_project_ids": ";".join(sorted(selected)),
    }


def greedy_allocation(projects, approvals, budget, mode):
    if mode == "support":
        ordered = sorted(projects, key=lambda p: (-len(approvals.get(p.project_id, [])), p.cost, p.project_id))
    elif mode == "density":
        ordered = sorted(projects, key=lambda p: (-(len(approvals.get(p.project_id, [])) / p.cost), -len(approvals.get(p.project_id, [])), p.project_id))
    else:
        raise ValueError(mode)
    selected, remaining = [], budget
    for project in ordered:
        if project.cost <= remaining:
            selected.append(project.project_id)
            remaining -= project.cost
    return selected


def random_allocations(projects, budget, approvals, voters, reps=100, seed=20261202):
    rows = []
    for rep in range(reps):
        rng = random.Random(seed + rep)
        ordered = list(projects)
        rng.shuffle(ordered)
        selected, remaining = [], budget
        for project in ordered:
            if project.cost <= remaining:
                selected.append(project.project_id)
                remaining -= project.cost
        rows.append(allocation_metrics(voters, projects, approvals, selected, budget))
    return rows


def load_dataset(path):
    meta, project_rows, vote_rows = read_pabulib_sections(path)
    voters = [r["voter_id"].strip() for r in vote_rows]
    projects = [ProjectInput(r["project_id"].strip(), int(r["cost"])) for r in project_rows]
    approvals = {p.project_id: [] for p in projects}
    for row in vote_rows:
        voter = row["voter_id"].strip()
        for pid in (row.get("vote") or "").split(","):
            pid = pid.strip()
            if pid in approvals:
                approvals[pid].append(voter)
    historical = [r["project_id"].strip() for r in project_rows if (r.get("selected") or "").strip() in {"1", "true", "True"}]
    return voters, projects, approvals, int(meta["budget"]), historical


def compare_dataset(path, random_reps=100, seed=20261202):
    voters, projects, approvals, budget, historical = load_dataset(path)
    mes = run_mes_add1u(voters, projects, approvals, budget)
    methods = {
        "MES+ADD1U": allocation_metrics(voters, projects, approvals, mes.selected_project_ids, budget),
        "Greedy: supporters": allocation_metrics(voters, projects, approvals, greedy_allocation(projects, approvals, budget, "support"), budget),
        "Greedy: support/cost": allocation_metrics(voters, projects, approvals, greedy_allocation(projects, approvals, budget, "density"), budget),
        "Pabulib historical": allocation_metrics(voters, projects, approvals, historical, budget),
    }
    random_rows = random_allocations(projects, budget, approvals, voters, random_reps, seed)
    random_summary = {"selected_project_ids": ""}
    for metric in ("project_count", "budget_used", "budget_utilization_pct", "voters_reached", "voter_reach_pct", "approval_edges_selected", "approval_edge_coverage_pct"):
        values = [row[metric] for row in random_rows]
        random_summary[metric] = round(sum(values) / len(values), 4)
        random_summary[metric + "_min"] = min(values)
        random_summary[metric + "_max"] = max(values)
    methods[f"Random mean ({random_reps})"] = random_summary
    return [{"dataset": path.stem, "method": method, "voters": len(voters), "projects_available": len(projects), "budget": budget, **metrics} for method, metrics in methods.items()]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--random-reps", type=int, default=100)
    parser.add_argument("--seed", type=int, default=20261202)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "benchmarks")
    args = parser.parse_args()
    rows = [row for path in args.files for row in compare_dataset(path, args.random_reps, args.seed)]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    fields = sorted({key for row in rows for key in row})
    with (args.output_dir / "budget_method_comparison.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    lines = ["# Vergleich alternativer Budgetverteilungsverfahren", "",
             "MES+ADD1U wird mit Greedy nach Unterstützerzahl, Greedy nach Unterstützerzahl/Kosten, historischer Pabulib-Auswahl und 100 zufälligen zulässigen Auswahlen verglichen.", "",
             "| Datensatz | Verfahren | Projekte | Budgetnutzung | Reichweite | Kantenabdeckung |",
             "|---|---|---:|---:|---:|---:|"]
    for row in rows:
        lines.append(f"| {row['dataset']} | {row['method']} | {row['project_count']:.1f} | {row['budget_utilization_pct']:.2f} % | {row['voter_reach_pct']:.2f} % | {row['approval_edge_coverage_pct']:.2f} % |")
    lines += ["", "## Grenzen", "", "- Greedy-Verfahren sind transparente Baselines, keine optimalen oder normativ neutralen Verfahren.",
              "- Zufallsauswahlen sind ein Verteilungs-Benchmark, kein sinnvoller demokratischer Vorschlag.",
              "- Historische Pabulib-Auswahl ist kein Ground Truth und kein Accuracy-Maß.",
              "- Die Metriken messen Zustimmung und Budgetnutzung, nicht Projektqualität, sozialen Nutzen oder Fairness.",
              "", "## Reproduktion", "", "```bash",
              "PYTHONPATH=. python scripts/compare_budget_allocation_methods.py /path/to/Poland_Warszawa_2021.pb /path/to/Poland_Warszawa_2023.pb /path/to/Netherlands_Amsterdam_2022_West.pb",
              "```"]
    (args.output_dir / "budget_method_comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Rows: {len(rows)}")


if __name__ == "__main__":
    main()
