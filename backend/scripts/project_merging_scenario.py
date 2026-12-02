#!/usr/bin/env python3
"""Compare separate proposals with a combined proposal using unioned support."""
from __future__ import annotations
import csv
from pathlib import Path
from app.services.mes_add1u import ProjectInput, run_mes_add1u

BALLOTS={"v0":["p0"],"v1":["p1","p3"],"v2":["p2","p3"],"v3":["p0","p3"],"v4":["p2"],
"v5":["p1"],"v6":[],"v7":["p1"],"v8":["p3"],"v9":["p3"],"v10":["p1"],
"v11":["p1","p2"],"v12":["p0","p3"],"v13":["p2"],"v14":["p1"],
"v15":["p0","p3"],"v16":["p0","p2"],"v17":["p1","p3"],"v18":["p1","p3"],
"v19":["p2"],"v20":["p1"],"v21":["p1"],"v22":["p0","p1","p2"],"v23":["p1"],
"v24":[],"v25":[],"v26":["p0"],"v27":["p1","p3"],"v28":[],"v29":[],
"v30":["p1","p3"],"v31":["p0","p3"],"v32":["p1","p2"],"v33":[],"v34":[]}

def allocate(projects, ballots, budget=45):
    voters=list(ballots)
    approvals={p.project_id:[v for v in voters if p.project_id in ballots[v]] for p in projects}
    return run_mes_add1u(voters,projects,approvals,budget)

def main():
    separate=[ProjectInput("p0",14),ProjectInput("p1",17),ProjectInput("p2",10),ProjectInput("p3",10)]
    merged=[ProjectInput("p2",10),ProjectInput("p3",10),ProjectInput("p0+p1",31)]
    merged_ballots={v:[p for p in ps if p not in ("p0","p1")]+(["p0+p1"] if "p0" in ps or "p1" in ps else []) for v,ps in BALLOTS.items()}
    before,after=allocate(separate,BALLOTS),allocate(merged,merged_ballots)
    rows=[{"scenario":"separate_p0_p1","selected":",".join(before.selected_project_ids),"total_cost":before.total_cost,"budget_left":before.budget_left},
          {"scenario":"merged_p0_p1","selected":",".join(after.selected_project_ids),"total_cost":after.total_cost,"budget_left":after.budget_left}]
    out=Path("project_merging_results.csv")
    with out.open("w",encoding="utf-8-sig",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(rows);print(f"Wrote {out}")

if __name__=="__main__":main()
