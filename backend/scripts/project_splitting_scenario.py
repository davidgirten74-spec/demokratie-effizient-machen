#!/usr/bin/env python3
"""Compare one project with an equal-cost split into two subprojects."""
from __future__ import annotations
import csv
from pathlib import Path
from app.services.mes_add1u import ProjectInput, run_mes_add1u

BALLOTS={"v0":["p0","p2","p3"],"v1":["p1"],"v2":["p0","p2"],"v3":["p2","p3"],
"v4":["p0","p3"],"v5":["p0","p3"],"v6":["p0","p1","p3"],"v7":["p0","p3"],
"v8":[],"v9":[],"v10":["p3"],"v11":[],"v12":["p3"],"v13":["p0"],"v14":["p1"],
"v15":["p2","p3"],"v16":[],"v17":["p1"],"v18":["p0","p3"],"v19":["p0","p2"],
"v20":["p3"],"v21":[],"v22":["p2"],"v23":["p0","p3"],"v24":["p2","p3"],
"v25":["p0","p1"],"v26":["p0","p2"],"v27":["p0"],"v28":["p0","p1"],"v29":[]}
BUDGET=90

def allocate(projects, ballots):
    voters=list(ballots)
    approvals={p.project_id:[v for v in voters if p.project_id in ballots[v]] for p in projects}
    return run_mes_add1u(voters,projects,approvals,BUDGET)

def main():
    original=[ProjectInput("p0",23),ProjectInput("p1",26),ProjectInput("p2",27),ProjectInput("p3",32)]
    split=[ProjectInput("p0",23),ProjectInput("p2",27),ProjectInput("p3",32),ProjectInput("p1a",13),ProjectInput("p1b",13)]
    baseline=allocate(original,BALLOTS)
    split_ballots={v:[p for p in ballot if p!="p1"]+(["p1a","p1b"] if "p1" in ballot else []) for v,ballot in BALLOTS.items()}
    split_result=allocate(split,split_ballots)
    rows=[{"scenario":"original_project_p1_cost_26","selected":",".join(baseline.selected_project_ids),"total_cost":baseline.total_cost,"budget_left":baseline.budget_left},
          {"scenario":"p1_split_into_p1a_p1b_cost_13_each","selected":",".join(split_result.selected_project_ids),"total_cost":split_result.total_cost,"budget_left":split_result.budget_left}]
    out=Path("project_splitting_results.csv")
    with out.open("w",encoding="utf-8-sig",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(rows);print(f"Wrote {out}")

if __name__=="__main__":main()
