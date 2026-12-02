#!/usr/bin/env python3
"""Synthetic small-minority coverage scenarios for MES+ADD1U."""
import argparse
import csv
from pathlib import Path
from app.services.mes_add1u import ProjectInput, run_mes_add1u

ROOT = Path(__file__).resolve().parents[2]


def build_profile(minority_pct, variant):
    total = 1000
    minority_count = round(total * minority_pct / 100)
    majority_count = total - minority_count
    minority = [f"min-{i:04d}" for i in range(minority_count)]
    majority = [f"maj-{i:04d}" for i in range(majority_count)]
    voters = majority + minority
    projects = [ProjectInput(f"MAJ-{i+1}", 1000) for i in range(4)]
    approvals = {p.project_id: [] for p in projects}
    for index, voter in enumerate(majority):
        approvals[f"MAJ-{index % 4 + 1}"].append(voter)
    if variant == "baseline":
        extra = [ProjectInput("MIN-1", 1000)]
        approvals["MIN-1"] = list(minority)
    elif variant == "fragmented":
        extra = [ProjectInput("MIN-1A", 500), ProjectInput("MIN-1B", 500)]
        approvals["MIN-1A"] = minority[::2]
        approvals["MIN-1B"] = minority[1::2]
    elif variant == "high_cost":
        extra = [ProjectInput("MIN-1", 2000)]
        approvals["MIN-1"] = list(minority)
    elif variant == "cross_support":
        extra = [ProjectInput("MIN-1", 1000)]
        approvals["MIN-1"] = list(minority) + majority[:round(majority_count * .05)]
    else:
        raise ValueError(f"Unknown variant: {variant}")
    projects.extend(extra)
    return voters, majority, minority, projects, approvals, 3000


def group_reach(group, approvals, selected):
    if not group:
        return 0.0, 0
    supported = set()
    for pid in selected:
        supported.update(approvals.get(pid, []))
    reached = len(set(group) & supported)
    return 100.0 * reached / len(group), reached


def run_scenarios():
    rows = []
    for share in (1, 2, 5, 10, 20, 30, 40):
        for variant in ("baseline", "fragmented", "high_cost", "cross_support"):
            voters, majority, minority, projects, approvals, budget = build_profile(share, variant)
            result = run_mes_add1u(voters, projects, approvals, budget)
            selected = set(result.selected_project_ids)
            minority_selected = sorted(pid for pid in selected if pid.startswith("MIN-"))
            maj_pct, maj_reached = group_reach(majority, approvals, selected)
            min_pct, min_reached = group_reach(minority, approvals, selected)
            rows.append({
                "minority_share_pct": share, "variant": variant, "voters": len(voters),
                "minority_voters": len(minority), "majority_voters": len(majority),
                "selected_projects": ";".join(result.selected_project_ids),
                "minority_projects_selected": ";".join(minority_selected),
                "minority_project_count_selected": len(minority_selected),
                "minority_reached": min_reached, "minority_reach_pct": round(min_pct, 4),
                "majority_reached": maj_reached, "majority_reach_pct": round(maj_pct, 4),
                "overall_voter_reach_pct": round(result.voter_reach_pct, 4),
                "budget_used": result.total_cost, "budget_left": result.budget_left,
                "budget_utilization_pct": round(result.budget_utilization_pct, 4),
            })
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "benchmarks" / "minority_group_scenarios.csv")
    args = parser.parse_args()
    rows = run_scenarios()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    lines = [
        "# Kleine Minderheiten – synthetische Szenarien", "",
        "1000 Stimmzettel, vier Mehrheitsprojekte und ein bis zwei Minderheitenprojekte; Budget 3000. Minderheitenanteil: 1, 2, 5, 10, 20, 30 oder 40 Prozent. Varianten: Basisprojekt, Projektfragmentierung, höhere Projektkosten und 5 Prozent Cross-Support aus der Mehrheit.", "",
        "| Minderheitenanteil | Variante | Minderheitenprojekt ausgewählt | Minderheitenreichweite | Mehrheitsreichweite | Gesamt-Reichweite |",
        "|---:|---|---|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(f"| {row['minority_share_pct']} % | {row['variant']} | {row['minority_projects_selected'] or 'Nein'} | {row['minority_reach_pct']:.2f} % | {row['majority_reach_pct']:.2f} % | {row['overall_voter_reach_pct']:.2f} % |")
    lines += ["", "## Grenzen", "", "- Konstruierte Tests, keine Prognose realer Wählergruppen.", "- Die Gruppen sind synthetisch und nicht demografisch.", "- Eine Auswahlgarantie oder Quote wäre eine eigenständige politische Regel, nicht Teil des MES+ADD1U-Kerns.", "- Reichweite misst Zustimmung zu ausgewählten Projekten, nicht realen Nutzen.", "", "## Reproduktion", "", "```bash", "PYTHONPATH=. python scripts/minority_group_scenarios.py", "```"]
    (args.output.parent / "minority_group_scenarios.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Scenarios: {len(rows)}")


if __name__ == "__main__":
    main()
