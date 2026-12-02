#!/usr/bin/env python3
"""Reproduce MES+ADD1U input-order perturbation checks on Pabulib files."""
from __future__ import annotations
import argparse
import csv
import random
from pathlib import Path
from app.services.mes_add1u import ProjectInput, run_mes_add1u


def parse_pabulib(path: Path):
    section, headers = None, []
    meta, projects, voters, approvals = {}, [], [], {}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        for row in csv.reader(handle, delimiter=";"):
            if not row:
                continue
            marker = row[0].strip().upper()
            if marker in {"META", "PROJECTS", "VOTES"}:
                section, headers = marker, []
                continue
            if not headers:
                headers = [value.strip().lower() for value in row]
                continue
            record = dict(zip(headers, row))
            if section == "META":
                meta[record.get("key", "")] = record.get("value", "")
            elif section == "PROJECTS":
                pid = str(record.get("project_id", "")).strip()
                if pid:
                    projects.append(ProjectInput(pid, int(float(record["cost"]))))
            elif section == "VOTES":
                voter = str(record.get("voter_id", record.get("vote_id", ""))).strip()
                if voter:
                    voters.append(voter)
                    for pid in (x.strip() for x in record.get("vote", "").split(",")):
                        if pid:
                            approvals.setdefault(pid, []).append(voter)
    if not meta.get("budget"):
        raise ValueError(f"Missing budget in {path}")
    return voters, projects, approvals, int(float(meta["budget"]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("benchmark_order_results"))
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for source in args.files:
        voters, projects, approvals, budget = parse_pabulib(source)
        baseline = run_mes_add1u(voters, projects, approvals, budget)
        variants = []
        for seed in (7, 19):
            shuffled = list(projects)
            random.Random(seed).shuffle(shuffled)
            variants.append((f"project_order_seed_{seed}",
                             run_mes_add1u(voters, shuffled, approvals, budget)))
        shuffled_voters = list(voters)
        random.Random(31).shuffle(shuffled_voters)
        shuffled_approvals = {pid: list(ids) for pid, ids in approvals.items()}
        rng = random.Random(37)
        for ids in shuffled_approvals.values():
            rng.shuffle(ids)
        variants.append(("voter_and_approval_order_seed_31_37",
                         run_mes_add1u(shuffled_voters, projects, shuffled_approvals, budget)))
        for label, result in variants:
            results.append({
                "dataset": source.name, "variant": label,
                "baseline_selected_count": len(baseline.selected_project_ids),
                "variant_selected_count": len(result.selected_project_ids),
                "same_selected_set": set(baseline.selected_project_ids) == set(result.selected_project_ids),
                "baseline_total_cost": baseline.total_cost, "variant_total_cost": result.total_cost,
                "same_total_cost": baseline.total_cost == result.total_cost,
            })
    csv_path = args.output_dir / "order_robustness.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    print(f"Variants passed: {sum(r['same_selected_set'] and r['same_total_cost'] for r in results)}/{len(results)}")
    print(f"Wrote {csv_path}")


if __name__ == "__main__":
    main()
