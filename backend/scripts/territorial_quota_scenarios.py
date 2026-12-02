#!/usr/bin/env python3
"""Compare MES+ADD1U with a separate illustrative territorial minimum rule."""
import argparse
import csv
from pathlib import Path
from app.services.mes_add1u import ProjectInput, run_mes_add1u

ROOT = Path(__file__).resolve().parents[2]


def build_profile(shares, voters_total=1000, budget=3000):
    districts = list(shares)
    counts = {name: round(voters_total * share / 100) for name, share in shares.items()}
    counts[districts[-1]] += voters_total - sum(counts.values())
    groups, voters, projects, approvals = {}, [], [], {}
    for district in districts:
        group = [f"{district}-v{i:04d}" for i in range(counts[district])]
        groups[district] = group
        voters.extend(group)
        for rank, share in enumerate((.8, .5, .2), start=1):
            pid = f"{district}-P{rank}"
            projects.append(ProjectInput(pid, 1000))
            approvals[pid] = group[:round(len(group) * share)]
    return voters, groups, projects, approvals, budget


def apply_territorial_minimum(districts, projects, approvals, baseline_order, budget):
    """Illustrative post-processing rule; not part of MES+ADD1U."""
    costs = {p.project_id: p.cost for p in projects}
    reserve = budget // len(districts)
    selected, spent, unmet = [], 0, []
    for district in districts:
        candidates = [p.project_id for p in projects if p.project_id.startswith(f"{district}-")]
        candidates.sort(key=lambda pid: (-len(approvals.get(pid, [])), costs[pid], pid))
        candidate = next((pid for pid in candidates if costs[pid] <= reserve and spent + costs[pid] <= budget), None)
        if candidate is None:
            unmet.append(district)
        else:
            selected.append(candidate)
            spent += costs[candidate]
    for pid in baseline_order:
        if pid not in selected and spent + costs[pid] <= budget:
            selected.append(pid)
            spent += costs[pid]
    return selected, spent, unmet


def reach_for_group(group, approvals, selected):
    supported = set()
    for pid in selected:
        supported.update(approvals.get(pid, []))
    reached = len(set(group) & supported)
    return reached, 100 * reached / len(group) if group else 0.0


def evaluate(shares):
    voters, groups, projects, approvals, budget = build_profile(shares)
    districts = list(shares)
    baseline = run_mes_add1u(voters, projects, approvals, budget)
    quota_selected, quota_spent, unmet = apply_territorial_minimum(districts, projects, approvals, baseline.selected_project_ids, budget)
    total_edges = sum(map(len, approvals.values()))
    baseline_edges = sum(len(approvals[pid]) for pid in baseline.selected_project_ids)
    quota_edges = sum(len(approvals[pid]) for pid in quota_selected)
    rows = []
    for district, group in groups.items():
        br, bp = reach_for_group(group, approvals, baseline.selected_project_ids)
        qr, qp = reach_for_group(group, approvals, quota_selected)
        rows.append({
            "scenario": "-".join(f"{k}{v}" for k, v in shares.items()), "district": district,
            "voters": len(group), "baseline_reached": br, "baseline_reach_pct": round(bp, 4),
            "quota_reached": qr, "quota_reach_pct": round(qp, 4), "reach_change_pp": round(qp - bp, 4),
            "baseline_selected_projects": ";".join(baseline.selected_project_ids),
            "quota_selected_projects": ";".join(quota_selected), "quota_unmet_districts": ";".join(unmet),
            "baseline_budget_used": baseline.total_cost, "quota_budget_used": quota_spent,
            "baseline_edge_coverage_pct": round(100 * baseline_edges / total_edges, 4) if total_edges else 0,
            "quota_edge_coverage_pct": round(100 * quota_edges / total_edges, 4) if total_edges else 0,
        })
    return rows


def run_all():
    scenarios = [
        {"A": 70, "B": 20, "C": 10}, {"A": 60, "B": 30, "C": 10},
        {"A": 50, "B": 45, "C": 5}, {"A": 34, "B": 33, "C": 33},
    ]
    return [row for shares in scenarios for row in evaluate(shares)]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "benchmarks" / "territorial_quota_scenarios.csv")
    args = parser.parse_args()
    rows = run_all()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    lines = [
        "# Territoriale Mindestquote – getrennte Szenariovariante", "",
        "Verglichen wird die unveränderte MES+ADD1U-Baseline mit einer separaten illustrativen Regel: zunächst ein höchstunterstütztes Projekt je Bezirk innerhalb eines Drittels des Gesamtbudgets, danach Auffüllen mit der MES+ADD1U-Auswahlreihenfolge, soweit Budget verbleibt. Das ist ausdrücklich kein Bestandteil von MES+ADD1U.", "",
        "| Szenario | Bezirk | Anteil | Baseline-Reichweite | Quote-Reichweite | Änderung |", "|---|---|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(f"| {row['scenario']} | {row['district']} | {row['voters']/10:.0f} % | {row['baseline_reach_pct']:.2f} % | {row['quota_reach_pct']:.2f} % | {row['reach_change_pp']:+.2f} pp |")
    lines += ["", "## Grenzen", "", "- Die Mindestquote ist eine illustrative politische Nebenbedingung, keine mathematisch oder demokratisch optimale Regel.", "- Gleiche Budgetanteile je Bezirk können Mittel in teurere oder weniger unterstützte Projekte lenken und die Kantenabdeckung verändern.", "- Kriterien für Bezirksgröße, Kosten, bezirksübergreifende Projekte und nicht ausgeschöpfte Reserven müssen politisch festgelegt werden.", "- Synthetische Szenarien sind keine Prognose realer Stadtteile.", "", "## Reproduktion", "", "```bash", "PYTHONPATH=. python scripts/territorial_quota_scenarios.py", "```"]
    (args.output.parent / "territorial_quota_scenarios.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Rows: {len(rows)}")


if __name__ == "__main__":
    main()
