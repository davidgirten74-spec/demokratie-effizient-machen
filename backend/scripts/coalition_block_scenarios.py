#!/usr/bin/env python3
"""Sweep coordinated approval shifts by an existing voter coalition."""
from __future__ import annotations
import csv
from pathlib import Path
from app.services.mes_add1u import ProjectInput, run_mes_add1u

PROJECTS=[ProjectInput("p0",30),ProjectInput("p1",30),ProjectInput("p2",30)]
BUDGET=60
VOTERS=[]
BASE={"p0":[],"p1":[],"p2":[]}
for group,count in enumerate([40,35,25]):
    for index in range(count):
        voter=f"g{group}-v{index}"
        VOTERS.append(voter)
        BASE[f"p{group}"].append(voter)

def allocate(approvals):
    return run_mes_add1u(VOTERS,PROJECTS,approvals,BUDGET)

def main():
    rows=[]
    for size in range(21):
        approvals={pid:list(ids) for pid,ids in BASE.items()}
        for voter in BASE["p1"][:size]:
            approvals["p1"].remove(voter)
            approvals["p2"].append(voter)
        result=allocate(approvals)
        rows.append({"coalition_size":size,"share_of_electorate_pct":round(100*size/len(VOTERS),2),
                     "selected_project_ids":",".join(result.selected_project_ids),
                     "total_cost":result.total_cost,"budget_left":result.budget_left})
    baseline=rows[0]["selected_project_ids"]
    first=next((r["coalition_size"] for r in rows if r["selected_project_ids"]!=baseline),None)
    out=Path("coalition_block_sweep.csv")
    with out.open("w",encoding="utf-8-sig",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(f"Baseline {baseline}; first selection change at coalition size {first}")
    print(f"Wrote {out}")

if __name__=="__main__": main()
