#!/usr/bin/env python3
"""Benchmark MES+ADD1U on small, medium and large synthetic portfolios."""
from __future__ import annotations
import csv, random, time
from pathlib import Path
from app.services.mes_add1u import ProjectInput, run_mes_add1u

SCENARIOS=[("small",100,5,0.35,12000),("medium",1000,50,0.15,180000),("large",5000,250,0.08,600000)]

def build(seed,n,m,probability,budget):
    rng=random.Random(seed)
    voters=[f"v{i:05d}" for i in range(n)]
    projects=[ProjectInput(f"p{i:04d}",rng.randint(1000,8000)) for i in range(m)]
    approvals={p.project_id:[] for p in projects}
    for i,p in enumerate(projects): approvals[p.project_id].append(voters[i % n])
    for voter in voters:
        for p in projects:
            if rng.random()<probability and voter not in approvals[p.project_id]:
                approvals[p.project_id].append(voter)
    return voters,projects,approvals,budget

def main():
    rows=[]
    for index,(label,n,m,p,budget) in enumerate(SCENARIOS):
        voters,projects,approvals,budget=build(20261202+index,n,m,p,budget)
        edges=sum(len(v) for v in approvals.values())
        started=time.perf_counter()
        result=run_mes_add1u(voters,projects,approvals,budget)
        elapsed=time.perf_counter()-started
        rows.append({"scenario":label,"voters":n,"projects":m,"approval_edges":edges,
                     "budget":budget,"selected_projects":len(result.selected_project_ids),
                     "total_cost":result.total_cost,"budget_left":result.budget_left,
                     "voters_reached":result.voters_reached,"voter_reach_pct":round(result.voter_reach_pct,4),
                     "edge_coverage_pct":round(result.approval_edge_coverage_pct,4),
                     "runtime_seconds":round(elapsed,6)})
    out=Path("portfolio_scale_benchmark.csv")
    with out.open("w",encoding="utf-8-sig",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    for row in rows: print(row)
    print(f"Wrote {out}")

if __name__=="__main__":main()
