#!/usr/bin/env python3
"""Quantify duplicate-identity/Sybil ballot influence on MES+ADD1U."""
from __future__ import annotations
import argparse
import csv
from pathlib import Path
from app.services.mes_add1u import ProjectInput, run_mes_add1u


def run_scenario(fake_count):
    voters, approvals = [], {"p0": [], "p1": [], "p2": []}
    for group, count in enumerate([40, 35, 25]):
        for index in range(count):
            voter = f"g{group}-v{index}"
            voters.append(voter)
            approvals[f"p{group}"].append(voter)
    for index in range(fake_count):
        voter = f"SIMULATED-ATTACK-{index}"
        voters.append(voter)
        approvals["p2"].append(voter)
    result = run_mes_add1u(
        voters,
        [ProjectInput("p0", 30), ProjectInput("p1", 30), ProjectInput("p2", 30)],
        approvals, 60,
    )
    return {
        "additional_fake_ballots": fake_count, "total_ballots": len(voters),
        "selected_project_ids": ",".join(result.selected_project_ids),
        "total_cost": result.total_cost, "budget_left": result.budget_left,
        "voters_reached": result.voters_reached,
        "voter_reach_pct": round(result.voter_reach_pct, 4),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-fake-ballots", type=int, default=40)
    parser.add_argument("--output", type=Path, default=Path("strategic_sybil_sweep.csv"))
    args = parser.parse_args()
    rows = [run_scenario(n) for n in range(args.max_fake_ballots + 1)]
    baseline = rows[0]["selected_project_ids"]
    flip = next((r["additional_fake_ballots"] for r in rows
                 if r["selected_project_ids"] != baseline), None)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Baseline: {baseline}; first selection change: {flip} extra fake ballots")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
