#!/usr/bin/env python3
"""Compare C++ and NumPy engines against the archived JavaScript reference."""
from __future__ import annotations
import json
import random
import subprocess
import tempfile
from pathlib import Path
from app.services.mes_add1u import ProjectInput, _run_python, run_mes_add1u

REFERENCE = Path(__file__).resolve().parents[1] / "reference" / "mes_add1u_reference.js"


def write_pb(path, voters, projects, ballots, budget):
    lines = ["META", "key;value", f"budget;{budget}", "PROJECTS", "project_id;cost;name"]
    lines.extend(f"{p.project_id};{p.cost};{p.project_id}" for p in projects)
    lines.extend(["VOTES", "voter_id;vote"])
    lines.extend(f"{v};{','.join(ballots[v])}" for v in voters)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    rng = random.Random(20261202)
    cases = 100
    for case in range(cases):
        n, m = rng.randint(3, 12), rng.randint(2, 9)
        voters = [f"v{i:02d}" for i in range(n)]
        projects = [ProjectInput(f"p{i:02d}", rng.randint(1, 15)) for i in range(m)]
        ballots = {v: set() for v in voters}
        for i, project in enumerate(projects):
            ballots[voters[i % n]].add(project.project_id)
        for voter in voters:
            for project in projects:
                if rng.random() < 0.32:
                    ballots[voter].add(project.project_id)
            if not ballots[voter]:
                ballots[voter].add(rng.choice(projects).project_id)
        ballot_lists = {v: [p.project_id for p in projects if p.project_id in ballots[v]] for v in voters}
        approvals = {p.project_id: [v for v in voters if p.project_id in ballots[v]] for p in projects}
        budget = rng.randint(max(p.cost for p in projects), sum(p.cost for p in projects))
        native = run_mes_add1u(voters, projects, approvals, budget)
        fallback = _run_python(voters, projects, approvals, budget)
        with tempfile.TemporaryDirectory(prefix="mes_diff_") as td:
            pb = Path(td) / "case.pb"
            write_pb(pb, voters, projects, ballot_lists, budget)
            completed = subprocess.run(["node", str(REFERENCE), str(pb)],
                                       capture_output=True, text=True, timeout=10)
            if completed.returncode:
                raise RuntimeError(f"JS reference failed case {case}: {completed.stderr}")
            reference = json.loads(completed.stdout)
        expected, expected_cost = reference["selected_projects"], reference["total_cost"]
        for label, result in (("native", native), ("fallback", fallback)):
            if result.selected_project_ids != expected or result.total_cost != expected_cost:
                raise AssertionError(
                    f"case {case} {label}: JS={expected}/{expected_cost}, "
                    f"actual={result.selected_project_ids}/{result.total_cost}"
                )
    print(f"PASS: {cases}/{cases} randomized cases match archived JS reference in C++ and NumPy")


if __name__ == "__main__":
    main()
