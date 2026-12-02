from app.services.mes_add1u import ProjectInput, run_mes_add1u


def test_matches_archived_js_reference_fixture():
    voters = ["v1", "v2", "v3", "v4"]
    projects = [ProjectInput("p1", 6), ProjectInput("p2", 5),
                ProjectInput("p3", 4), ProjectInput("p4", 3)]
    approvals = {
        "p1": ["v1", "v2", "v4"], "p2": ["v1", "v3"],
        "p3": ["v2", "v3"], "p4": ["v3", "v4"],
    }
    result = run_mes_add1u(voters, projects, approvals, 10)
    assert result.selected_project_ids == ["p1", "p4"]
    assert result.total_cost == 9
    assert result.budget_left == 1
    assert result.voters_reached == 4
    assert result.approval_edges_total == 9
    assert result.approval_edges_selected == 5
    assert result.max_selected_projects_on_one_ballot == 2


def test_add1_round_and_utilitarian_completion():
    voters = ["v0", "v1", "v2", "v3", "v4"]
    projects = [
        ProjectInput("p0", 4), ProjectInput("p1", 3), ProjectInput("p2", 10),
        ProjectInput("p3", 6), ProjectInput("p4", 3), ProjectInput("p5", 3),
        ProjectInput("p6", 8),
    ]
    approvals = {
        "p0": ["v0", "v3"], "p1": ["v0", "v4"],
        "p2": ["v0", "v1", "v3"], "p3": ["v0", "v2", "v3", "v4"],
        "p4": ["v0", "v2", "v3", "v4"], "p5": ["v3"], "p6": [],
    }
    result = run_mes_add1u(voters, projects, approvals, 18)
    assert result.mes_selected_project_ids == ["p3", "p4", "p0"]
    assert result.utilitarian_added_project_ids == ["p1"]
    assert result.selected_project_ids == ["p3", "p4", "p0", "p1"]
    assert result.add1_rounds == 1
    assert result.virtual_budget == 23
    assert result.total_cost == 16
    assert result.budget_left == 2


def test_unapproved_affordable_project_does_not_stall():
    voters = ["v1"]
    projects = [ProjectInput("approved", 2), ProjectInput("unapproved", 1)]
    result = run_mes_add1u(voters, projects, {"approved": ["v1"], "unapproved": []}, 5)
    assert result.mes_selected_project_ids == ["approved"]
    assert result.utilitarian_added_project_ids == ["unapproved"]
    assert result.total_cost == 3


def test_duplicate_voters_and_fractional_money_are_rejected():
    import pytest
    with pytest.raises(ValueError, match="unique"):
        run_mes_add1u(["v1", "v1"], [ProjectInput("p1", 1)], {"p1": ["v1"]}, 1)
    with pytest.raises(ValueError):
        run_mes_add1u(["v1"], [ProjectInput("p1", 1)], {"p1": ["v1"]}, 1.5)
