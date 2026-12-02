import pytest

from app.services.participation_metrics import calculate_participation_metrics
from app.services.mes_add1u import ProjectInput, run_mes_add1u


def test_reach_and_edge_coverage_match_hand_calculation():
    voters = ["v1", "v2", "v3", "v4"]
    approvals = {"pA": ["v1", "v2"], "pB": ["v2", "v3"], "pC": ["v4"]}

    one_selected = calculate_participation_metrics(voters, approvals, ["pA"])
    assert one_selected == {
        "voters_reached": 2,
        "voter_reach_pct": 50.0,
        "approval_edges_total": 5,
        "approval_edges_selected": 2,
        "approval_edge_coverage_pct": 40.0,
        "max_selected_projects_on_one_ballot": 1,
    }

    two_selected = calculate_participation_metrics(voters, approvals, ["pA", "pB"])
    assert two_selected["voters_reached"] == 3
    assert two_selected["voter_reach_pct"] == 75.0
    assert two_selected["approval_edges_selected"] == 4
    assert two_selected["approval_edge_coverage_pct"] == 80.0
    assert two_selected["max_selected_projects_on_one_ballot"] == 2


def test_empty_approval_profile_has_zero_coverage():
    result = calculate_participation_metrics(["v1", "v2"], {"pA": [], "pB": []}, ["pA"])
    assert result["voters_reached"] == 0
    assert result["voter_reach_pct"] == 0.0
    assert result["approval_edges_total"] == 0
    assert result["approval_edge_coverage_pct"] == 0.0


@pytest.mark.parametrize("approvals", [
    {"pA": ["v1", "v1"]},
    {"pA": ["unknown"]},
])
def test_invalid_approval_profiles_are_rejected(approvals):
    with pytest.raises(ValueError):
        calculate_participation_metrics(["v1", "v2"], approvals, ["pA"])


def test_engine_metrics_match_independent_recalculation(monkeypatch):
    import app.services.mes_add1u as engine

    voters = ["v1", "v2", "v3", "v4"]
    projects = [ProjectInput("pA", 3), ProjectInput("pB", 3), ProjectInput("pC", 3)]
    approvals = {"pA": ["v1", "v2"], "pB": ["v2", "v3"], "pC": ["v4"]}

    # Exercise the Python fallback independently of whether a compiler exists.
    monkeypatch.setattr(engine, "_native_binary", lambda: None)
    result = engine.run_mes_add1u(voters, projects, approvals, 6)
    independent = calculate_participation_metrics(voters, approvals, result.selected_project_ids)

    assert result.voters_reached == independent["voters_reached"]
    assert result.voter_reach_pct == independent["voter_reach_pct"]
    assert result.approval_edges_total == independent["approval_edges_total"]
    assert result.approval_edges_selected == independent["approval_edges_selected"]
    assert result.approval_edge_coverage_pct == independent["approval_edge_coverage_pct"]
    assert result.max_selected_projects_on_one_ballot == independent["max_selected_projects_on_one_ballot"]


def test_native_engine_metrics_match_independent_recalculation():
    import app.services.mes_add1u as engine

    binary = engine._native_binary()
    if binary is None:
        pytest.skip("Native C++ compiler is not available")
    voters = ["v1", "v2", "v3", "v4"]
    projects = [ProjectInput("pA", 3), ProjectInput("pB", 3), ProjectInput("pC", 3)]
    approvals = {"pA": ["v1", "v2"], "pB": ["v2", "v3"], "pC": ["v4"]}
    result = engine._run_native(voters, projects, approvals, 6, binary)
    independent = calculate_participation_metrics(voters, approvals, result.selected_project_ids)

    assert result.voters_reached == independent["voters_reached"]
    assert result.voter_reach_pct == independent["voter_reach_pct"]
    assert result.approval_edges_total == independent["approval_edges_total"]
    assert result.approval_edges_selected == independent["approval_edges_selected"]
    assert result.approval_edge_coverage_pct == independent["approval_edge_coverage_pct"]
    assert result.max_selected_projects_on_one_ballot == independent["max_selected_projects_on_one_ballot"]
