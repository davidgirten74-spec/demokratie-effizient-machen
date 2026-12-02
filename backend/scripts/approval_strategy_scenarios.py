#!/usr/bin/env python3
"""Compare sincere, selectively withheld and over-inclusive approval ballots."""
from __future__ import annotations
import csv
from pathlib import Path
from app.services.mes_add1u import ProjectInput, run_mes_add1u

BALLOTS = {
"v0":["p0","p1","p3"],"v1":["p1","p3"],"v2":["p2"],"v3":["p1","p3"],
"v4":["p0","p1"],"v5":[],"v6":["p2"],"v7":["p0"],"v8":["p0","p3"],
"v9":["p0","p2"],"v10":["p2"],"v11":["p1","p2"],"v12":["p0","p3"],
"v13":["p2"],"v14":["p0","p1","p2"],"v15":["p2","p3"],"v16":["p1","p3"],
"v17":["p0","p1","p2","p3"],"v18":["p3"],"v19":["p1","p2"],"v20":[],
"v21":[],"v22":["p3"],"v23":[],"v24":["p0","p3"],"v25":["p0","p2","p3"],
"v26":["p0","p2","p3"],"v27":["p0","p1","p3"],"v28":["p0","p1","p3"],
"v29":["p0"],"v30":["p0","p1","p3"],"v31":["p0","p2"],"v32":["p2","p3"],
"v33":["p0","p1","p3"],"v34":["p2"],"v35":["p1","p3"],"v36":["p1"],
"v37":["p1","p3"],"v38":["p0","p3"],"v39":["p0","p2"]}
PROJECTS=[ProjectInput("p0",19),ProjectInput("p1",22),ProjectInput("p2",15),ProjectInput("p3",34)]
BUDGET=73

def evaluate(label, profile):
    voters=list(profile)
    approvals={p.project_id:[v for v in voters if p.project_id in profile[v]] for p in PROJECTS}
    result=run_mes_add1u(voters,PROJECTS,approvals,BUDGET)
    return {"strategy":label,"voters":len(voters),
            "project_support_counts":";".join(f"{pid}:{len(ids)}" for pid,ids in approvals.items()),
            "selected_project_ids":",".join(result.selected_project_ids),
            "mes_selected_project_ids":",".join(result.mes_selected_project_ids),
            "utilitarian_added_project_ids":",".join(result.utilitarian_added_project_ids),
            "total_cost":result.total_cost,"budget_left":result.budget_left}

def main():
    sincere={v:list(ps) for v,ps in BALLOTS.items()}
    selective={v:list(ps) for v,ps in BALLOTS.items()}
    for voter in ("v0","v1","v3","v8"): selective[voter].remove("p3")
    over={v:list(ps) for v,ps in BALLOTS.items()}
    for voter in ("v5","v6","v7","v8","v9"):
        if "p1" not in over[voter]: over[voter].append("p1")
    rows=[evaluate("sincere_baseline",sincere),evaluate("selective_withholding_p3",selective),evaluate("overinclusive_add_p1",over)]
    out=Path("approval_strategy_results.csv")
    with out.open("w",encoding="utf-8-sig",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    for row in rows: print(row["strategy"],row["selected_project_ids"])
    print(f"Wrote {out}")

if __name__=="__main__": main()
