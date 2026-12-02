from app.services.mes_add1u import ProjectInput
from scripts.compare_budget_allocation_methods import allocation_metrics, greedy_allocation, random_allocations


def test_greedy_support_and_density_respect_budget():
    projects = [ProjectInput("p1", 6), ProjectInput("p2", 4), ProjectInput("p3", 5)]
    approvals = {"p1": ["v1", "v2", "v3"], "p2": ["v1", "v2"], "p3": ["v1", "v2", "v3", "v4"]}
    for mode in ("support", "density"):
        selected = greedy_allocation(projects, approvals, 9, mode)
        assert sum(p.cost for p in projects if p.project_id in selected) <= 9


def test_allocation_metrics_match_hand_calculation():
    voters = ["v1", "v2", "v3"]
    projects = [ProjectInput("p1", 5), ProjectInput("p2", 5)]
    approvals = {"p1": ["v1", "v2"], "p2": ["v2", "v3"]}
    result = allocation_metrics(voters, projects, approvals, ["p1"], 10)
    assert result["voters_reached"] == 2
    assert result["voter_reach_pct"] == 66.6667
    assert result["approval_edge_coverage_pct"] == 50.0


def test_random_baseline_is_reproducible_with_fixed_seed():
    voters = ["v1", "v2", "v3"]
    projects = [ProjectInput("p1", 4), ProjectInput("p2", 3), ProjectInput("p3", 5)]
    approvals = {"p1": ["v1", "v2"], "p2": ["v2", "v3"], "p3": ["v1"]}
    assert random_allocations(projects, 7, approvals, voters, reps=5, seed=19) == random_allocations(projects, 7, approvals, voters, reps=5, seed=19)
