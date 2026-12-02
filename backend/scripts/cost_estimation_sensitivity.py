#!/usr/bin/env python3
"""Sweep one project's reported cost to measure allocation sensitivity."""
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

def main():
    voters=list(BALLOTS); rows=[]
    for p1_cost in range(15,43):
        projects=[ProjectInput("p0",23),ProjectInput("p1",p1_cost),ProjectInput("p2",27),ProjectInput("p3",32)]
        approvals={p.project_id:[v for v in voters if p.project_id in BALLOTS[v]] for p in projects}
        result=run_mes_add1u(voters,projects,approvals,90)
        rows.append({"reported_p1_cost":p1_cost,"selected_project_ids":",".join(result.selected_project_ids),
                     "total_cost":result.total_cost,"budget_left":result.budget_left})
    out=Path("cost_estimation_sensitivity.csv")
    with out.open("w",encoding="utf-8-sig",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(f"Wrote {out}")

if __name__=="__main__":main()
