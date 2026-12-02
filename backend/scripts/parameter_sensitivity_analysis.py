#!/usr/bin/env python3
"""Reproducible MES+ADD1U sensitivity sweep on a synthetic profile."""
import argparse
import csv
import random
import statistics
import time
from collections import defaultdict
from pathlib import Path

from app.services.mes_add1u import ProjectInput, run_mes_add1u

ROOT = Path(__file__).resolve().parents[2]


def build_baseline(seed=20261202):
    rng = random.Random(seed)
    voters = [f"v{i:04d}" for i in range(500)]
    projects = [ProjectInput(f"p{i:03d}", rng.randint(100, 900)) for i in range(30)]
    approvals = {p.project_id: [voters[i]] for i, p in enumerate(projects)}
    for voter in voters:
        for project in projects:
            if rng.random() < 0.18 and voter not in approvals[project.project_id]:
                approvals[project.project_id].append(voter)
    return voters, projects, approvals, 9000


def jaccard(left, right):
    union = left | right
    return len(left & right) / len(union) if union else 1.0


def perturb_costs(projects, magnitude_pct, direction, seed):
    rng = random.Random(seed)
    result = []
    for project in projects:
        delta = max(1, round(project.cost * rng.uniform(0, magnitude_pct / 100)))
        cost = project.cost + delta if direction == "up" else max(1, project.cost - delta)
        result.append(ProjectInput(project.project_id, cost))
    return result


def perturb_approvals(voters, projects, approvals, magnitude_pct, seed):
    rng = random.Random(seed)
    changed = {pid: list(ids) for pid, ids in approvals.items()}
    edge_count = sum(len(ids) for ids in approvals.values())
    toggle_count = min(len(voters) * len(projects), round(edge_count * magnitude_pct / 100))
    matrix = [(p.project_id, v) for p in projects for v in voters]
    for pid, voter in rng.sample(matrix, k=min(toggle_count, len(matrix))):
        if voter in changed[pid]:
            changed[pid].remove(voter)
        else:
            changed[pid].append(voter)
    return changed, toggle_count


def make_row(factor, magnitude, direction, replicate, seed, baseline, result, toggled=None, elapsed=0):
    base = set(baseline.selected_project_ids)
    selected = set(result.selected_project_ids)
    return {
        "factor": factor, "magnitude_pct": magnitude, "direction": direction,
        "replicate": replicate, "seed": seed, "baseline_selected_count": len(base),
        "selected_count": len(selected), "jaccard_selection_overlap": round(jaccard(base, selected), 6),
        "selection_changed": selected != base, "projects_added": ";".join(sorted(selected - base)),
        "projects_removed": ";".join(sorted(base - selected)), "budget_used": result.total_cost,
        "budget_left": result.budget_left, "budget_utilization_pct": round(result.budget_utilization_pct, 4),
        "voter_reach_pct": round(result.voter_reach_pct, 4),
        "approval_edge_coverage_pct": round(result.approval_edge_coverage_pct, 4),
        "approval_edges_toggled": toggled if toggled is not None else "",
        "runtime_seconds": round(elapsed, 6),
    }


def run_sweep(replicates=10, seed=20261202):
    voters, projects, approvals, budget = build_baseline(seed)
    baseline = run_mes_add1u(voters, projects, approvals, budget)
    rows = []
    for magnitude in (1, 5, 10):
        for direction in ("up", "down"):
            for rep in range(replicates):
                run_seed = seed + magnitude * 10000 + (1 if direction == "up" else 2) * 100 + rep
                changed_projects = perturb_costs(projects, magnitude, direction, run_seed)
                start = time.perf_counter()
                result = run_mes_add1u(voters, changed_projects, approvals, budget)
                rows.append(make_row("project_cost", magnitude, direction, rep, run_seed, baseline, result,
                                     elapsed=time.perf_counter() - start))
        for rep in range(replicates):
            run_seed = seed + magnitude * 20000 + rep
            changed_approvals, toggled = perturb_approvals(voters, projects, approvals, magnitude, run_seed)
            start = time.perf_counter()
            result = run_mes_add1u(voters, projects, changed_approvals, budget)
            rows.append(make_row("approval_edges", magnitude, "toggle", rep, run_seed, baseline, result,
                                 toggled=toggled, elapsed=time.perf_counter() - start))
        for direction in ("up", "down"):
            for rep in range(replicates):
                run_seed = seed + magnitude * 30000 + (1 if direction == "up" else 2) * 100 + rep
                varied_budget = max(1, round(budget * (1 + magnitude / 100 if direction == "up" else 1 - magnitude / 100)))
                start = time.perf_counter()
                result = run_mes_add1u(voters, projects, approvals, varied_budget)
                rows.append(make_row("total_budget", magnitude, direction, rep, run_seed, baseline, result,
                                     elapsed=time.perf_counter() - start))
    return baseline, rows


def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[(row["factor"], row["magnitude_pct"], row["direction"])].append(row)
    result = []
    for (factor, magnitude, direction), group in sorted(groups.items()):
        result.append({
            "factor": factor, "magnitude_pct": magnitude, "direction": direction, "replicates": len(group),
            "selection_change_rate_pct": round(100 * sum(r["selection_changed"] for r in group) / len(group), 2),
            "mean_jaccard_overlap": round(statistics.mean(r["jaccard_selection_overlap"] for r in group), 6),
            "min_jaccard_overlap": min(r["jaccard_selection_overlap"] for r in group),
            "mean_budget_utilization_pct": round(statistics.mean(r["budget_utilization_pct"] for r in group), 4),
            "mean_voter_reach_pct": round(statistics.mean(r["voter_reach_pct"] for r in group), 4),
            "mean_edge_coverage_pct": round(statistics.mean(r["approval_edge_coverage_pct"] for r in group), 4),
            "mean_runtime_seconds": round(statistics.mean(r["runtime_seconds"] for r in group), 6),
        })
    return result


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--replicates", type=int, default=10)
    parser.add_argument("--seed", type=int, default=20261202)
    args = parser.parse_args()
    if not 1 <= args.replicates <= 100:
        parser.error("--replicates must be between 1 and 100")
    baseline, rows = run_sweep(args.replicates, args.seed)
    summary = summarize(rows)
    out = ROOT / "benchmarks"
    write_csv(out / "parameter_sensitivity_results.csv", rows)
    write_csv(out / "parameter_sensitivity_summary.csv", summary)
    print(f"Baseline selection: {','.join(baseline.selected_project_ids)}")
    print(f"Sensitivity runs: {len(rows)}; summary groups: {len(summary)}")
    print(f"Detailed results: {out / 'parameter_sensitivity_results.csv'}")
    print(f"Summary: {out / 'parameter_sensitivity_summary.csv'}")


if __name__ == "__main__":
    main()
