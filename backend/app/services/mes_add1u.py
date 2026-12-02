"""MES + ADD1U engine adapter.

Default execution uses the compiled C++ port of the archived JavaScript reference.
A vectorized NumPy fallback supports smaller installations without a compiler.
All money is represented in integer currency units.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from threading import Lock
from typing import Sequence
import json
import os
import platform
import shutil
import subprocess
import tempfile

import numpy as np

ALGORITHM_ID = "MES+ADD1U"
ALGORITHM_VERSION = "peters-mes-js-port-cpp-1.1.0"
ALGORITHM_REFERENCE = "https://gist.github.com/DominikPeters/5eb217aced7e4355ed1745c7f38eb206"

def get_execution_metadata() -> dict:
    """Describe the engine path and runtime used by the current installation."""
    compiler = shutil.which("g++") or shutil.which("clang++") or shutil.which("c++")
    compiler_version = None
    if compiler:
        try:
            completed = subprocess.run(
                [compiler, "--version"], capture_output=True, text=True, timeout=5
            )
            compiler_version = (completed.stdout or completed.stderr).splitlines()[0][:240]
        except (OSError, subprocess.SubprocessError, IndexError):
            compiler_version = "unavailable"
    return {
        "engine": "native_cpp" if compiler else "numpy_fallback",
        "compiler": Path(compiler).name if compiler else None,
        "compiler_version": compiler_version,
        "python_version": platform.python_version(),
        "numpy_version": np.__version__,
        "fallback_ballot_limit": 2500,
        "money_representation": "integer_currency_units",
    }



@dataclass(frozen=True)
class ProjectInput:
    project_id: str
    cost: int


@dataclass(frozen=True)
class MESResult:
    selected_project_ids: list[str]
    mes_selected_project_ids: list[str]
    utilitarian_added_project_ids: list[str]
    add1_rounds: int
    virtual_budget: int
    total_cost: int
    budget_left: int
    budget_utilization_pct: float
    voters: int
    voters_reached: int
    voter_reach_pct: float
    approval_edges_total: int
    approval_edges_selected: int
    approval_edge_coverage_pct: float
    max_selected_projects_on_one_ballot: int
    projects: list[dict]


def _mes_fixed_budget(voter_ids: Sequence[str], projects: Sequence[ProjectInput],
                      approvals: dict[str, list[str]], total_budget: int) -> list[str]:
    if not voter_ids:
        return []
    voter_index = {voter: index for index, voter in enumerate(voter_ids)}
    budgets = np.full(len(voter_ids), float(total_budget) / len(voter_ids), dtype=np.float64)
    project_order = [p.project_id for p in projects]
    supporter_indices = {
        pid: np.asarray([voter_index[v] for v in approvals.get(pid, [])], dtype=np.int64)
        for pid in project_order
    }
    remaining = {p.project_id: len(supporter_indices[p.project_id]) for p in projects
                 if p.cost > 0 and len(supporter_indices[p.project_id]) > 0}
    cost = {p.project_id: p.cost for p in projects}
    committee: list[str] = []
    while True:
        remaining_sorted = sorted(remaining.keys(), key=lambda pid: -remaining[pid])
        best = None
        best_eff_vote_count = 0.0
        best_max_payment = float("inf")
        for pid in remaining_sorted:
            if remaining[pid] < best_eff_vote_count:
                break
            indices = supporter_indices[pid]
            current_budgets = budgets[indices]
            capacity = float(np.cumsum(current_budgets, dtype=np.float64)[-1])
            if capacity < cost[pid]:
                del remaining[pid]
                continue
            sorted_budgets = np.sort(current_budgets, kind="stable")
            prefix = np.empty(len(sorted_budgets) + 1, dtype=np.float64)
            prefix[0] = 0.0
            np.cumsum(sorted_budgets, dtype=np.float64, out=prefix[1:])
            denominators = np.arange(len(sorted_budgets), 0, -1, dtype=np.float64)
            max_payments = (cost[pid] - prefix[:-1]) / denominators
            crossing = np.flatnonzero(max_payments <= sorted_budgets)
            if crossing.size == 0:
                del remaining[pid]
                continue
            j = int(crossing[0])
            max_payment = float(max_payments[j])
            eff_vote_count = cost[pid] / max_payment
            remaining[pid] = eff_vote_count
            if eff_vote_count > best_eff_vote_count:
                best_eff_vote_count = eff_vote_count
                best_max_payment = max_payment
                best = pid
        if best is None:
            break
        committee.append(best)
        indices = supporter_indices[best]
        budgets[indices] -= np.minimum(budgets[indices], best_max_payment)
        del remaining[best]
    return committee


def _validate(voter_ids, projects, approvals, budget):
    if not isinstance(budget, int) or isinstance(budget, bool) or budget <= 0:
        raise ValueError("Budget must be a positive integer currency unit.")
    if not voter_ids or any(not isinstance(v, str) or not v for v in voter_ids):
        raise ValueError("At least one non-empty voter ID is required.")
    if not projects:
        raise ValueError("At least one project is required.")
    if len(voter_ids) != len(set(voter_ids)):
        raise ValueError("Voter IDs must be unique.")
    ids = [p.project_id for p in projects]
    if any(not isinstance(pid, str) or not pid for pid in ids) or len(ids) != len(set(ids)):
        raise ValueError("Project IDs must be non-empty and unique.")
    if any(not isinstance(p.cost, int) or isinstance(p.cost, bool) or p.cost <= 0 for p in projects):
        raise ValueError("Project costs must be positive integer currency units.")
    if set(approvals) - set(ids):
        raise ValueError("Approvals contain an unknown project.")
    voter_set = set(voter_ids)
    for supporters in approvals.values():
        if len(supporters) != len(set(supporters)) or not set(supporters) <= voter_set:
            raise ValueError("Approvals contain duplicate or unknown voters.")


def _run_python(voter_ids, projects, approvals, budget):
    _validate(voter_ids, projects, approvals, budget)
    costs = {p.project_id: p.cost for p in projects}
    mes = _mes_fixed_budget(voter_ids, projects, approvals, budget)
    current = sum(costs[pid] for pid in mes)
    virtual_budget = budget
    rounds = 0
    while True:
        non_exhaustive = any(
            approvals.get(pid) and pid not in mes and current + costs[pid] <= budget
            for pid in costs
        )
        if not non_exhaustive:
            break
        next_budget = virtual_budget + len(voter_ids)
        next_mes = _mes_fixed_budget(voter_ids, projects, approvals, next_budget)
        next_cost = sum(costs[pid] for pid in next_mes)
        if next_cost <= budget:
            virtual_budget, mes, current = next_budget, next_mes, next_cost
            rounds += 1
        else:
            break
    sorted_projects = sorted(projects, key=lambda p: -len(approvals.get(p.project_id, [])))
    selected = set(mes)
    greedy = []
    for project in sorted_projects:
        pid = project.project_id
        if pid not in selected and current + costs[pid] <= budget:
            mes.append(pid)
            selected.add(pid)
            greedy.append(pid)
            current += costs[pid]
    reached = set()
    edges_total = edges_selected = max_load = 0
    project_rows = []
    mes_only = mes[:-len(greedy)] if greedy else list(mes)
    for voter in voter_ids:
        supported = [p.project_id for p in projects if voter in approvals.get(p.project_id, [])]
        load = sum(pid in selected for pid in supported)
        edges_total += len(supported)
        edges_selected += load
        if load:
            reached.add(voter)
        max_load = max(max_load, load)
    for p in projects:
        pid = p.project_id
        project_rows.append({
            "project_id": pid, "cost": costs[pid],
            "supporters": len(approvals.get(pid, [])),
            "selected": pid in selected,
            "selection_order": mes.index(pid) + 1 if pid in selected else None,
            "selected_by": "MES+ADD1U" if pid in mes_only else (
                "UTILITARIAN_COMPLETION" if pid in greedy else None
            ),
        })
    return MESResult(
        selected_project_ids=mes, mes_selected_project_ids=mes_only,
        utilitarian_added_project_ids=greedy, add1_rounds=rounds,
        virtual_budget=virtual_budget, total_cost=current, budget_left=budget-current,
        budget_utilization_pct=100.0*current/budget, voters=len(voter_ids),
        voters_reached=len(reached), voter_reach_pct=100.0*len(reached)/len(voter_ids),
        approval_edges_total=edges_total, approval_edges_selected=edges_selected,
        approval_edge_coverage_pct=100.0*edges_selected/edges_total if edges_total else 0.0,
        max_selected_projects_on_one_ballot=max_load, projects=project_rows,
    )


_COMPILE_LOCK = Lock()


def _native_binary():
    source = Path(__file__).resolve().parents[1] / "native" / "mes_add1u.cpp"
    compiler = shutil.which("g++") or shutil.which("clang++") or shutil.which("c++")
    if compiler is None:
        return None
    build_dir = Path(tempfile.gettempdir()) / "demokratie_effizient_mvp"
    build_dir.mkdir(parents=True, exist_ok=True)
    binary = build_dir / "mes_add1u_engine"
    with _COMPILE_LOCK:
        if binary.exists() and binary.stat().st_mtime >= source.stat().st_mtime:
            return binary
        tmp = build_dir / f"mes_add1u_engine.{os.getpid()}.tmp"
        try:
            completed = subprocess.run(
                [compiler, "-O3", "-DNDEBUG", "-std=c++17", str(source), "-o", str(tmp)],
                capture_output=True, text=True, timeout=120,
            )
            if completed.returncode:
                raise RuntimeError(f"MES+ADD1U compile failed: {completed.stderr[-2000:]}")
            os.replace(tmp, binary)
        finally:
            if tmp.exists():
                tmp.unlink()
    return binary


def _run_native(voter_ids, projects, approvals, budget, binary):
    voter_numbers = {v: str(i) for i, v in enumerate(voter_ids)}
    project_numbers = {p.project_id: str(i) for i, p in enumerate(projects)}
    lines = ["meta", "key;value", f"budget;{budget}", "projects", "project_id;cost;name"]
    lines.extend(f"{project_numbers[p.project_id]};{p.cost};" for p in projects)
    lines.extend(["votes", "voter_id;vote"])
    by_voter = {v: [] for v in voter_ids}
    for pid, supporters in approvals.items():
        for voter in supporters:
            by_voter[voter].append(project_numbers[pid])
    lines.extend(f"{voter_numbers[v]};{','.join(by_voter[v])}" for v in voter_ids)
    with tempfile.TemporaryDirectory(prefix="demokratie_mes_") as workdir:
        path = Path(workdir) / "input.pb"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        completed = subprocess.run([str(binary), str(path)], capture_output=True,
                                    text=True, timeout=180)
        if completed.returncode:
            raise RuntimeError(f"MES+ADD1U engine failed: {completed.stderr[-2000:]}")
        raw = json.loads(completed.stdout)
    selected = [projects[int(pid)].project_id for pid in raw["selected_projects"]]
    greedy = [projects[int(pid)].project_id for pid in raw["greedy_added"]]
    mes_only = selected[:-len(greedy)] if greedy else list(selected)
    selected_set, greedy_set = set(selected), set(greedy)
    rows = []
    for p in projects:
        pid = p.project_id
        rows.append({
            "project_id": pid, "cost": p.cost,
            "supporters": len(approvals.get(pid, [])), "selected": pid in selected_set,
            "selection_order": selected.index(pid)+1 if pid in selected_set else None,
            "selected_by": "UTILITARIAN_COMPLETION" if pid in greedy_set else (
                "MES+ADD1U" if pid in selected_set else None
            ),
        })
    edges_total, edges_selected = int(raw["approval_edges_total"]), int(raw["approval_edges_selected"])
    reached, total_cost = int(raw["voters_reached"]), int(raw["total_cost"])
    return MESResult(
        selected_project_ids=selected, mes_selected_project_ids=mes_only,
        utilitarian_added_project_ids=greedy, add1_rounds=int(raw["add1_rounds"]),
        virtual_budget=int(raw["mes_budget_total"]), total_cost=total_cost,
        budget_left=budget-total_cost, budget_utilization_pct=100.0*total_cost/budget,
        voters=len(voter_ids), voters_reached=reached,
        voter_reach_pct=100.0*reached/len(voter_ids), approval_edges_total=edges_total,
        approval_edges_selected=edges_selected,
        approval_edge_coverage_pct=100.0*edges_selected/edges_total if edges_total else 0.0,
        max_selected_projects_on_one_ballot=int(raw["max_selected_projects_on_one_ballot"]),
        projects=rows,
    )


def run_mes_add1u(voter_ids: Sequence[str], projects: Sequence[ProjectInput],
                  approvals: dict[str, list[str]], budget: int) -> MESResult:
    _validate(voter_ids, projects, approvals, budget)
    binary = _native_binary()
    if binary is not None:
        return _run_native(voter_ids, projects, approvals, budget, binary)
    if len(voter_ids) > 2500:
        raise RuntimeError("A C++ compiler is required for more than 2,500 ballots.")
    return _run_python(voter_ids, projects, approvals, budget)
