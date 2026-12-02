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

def test_empty_project_portfolio_is_rejected():
    import pytest
    with pytest.raises(ValueError, match="At least one project"):
        run_mes_add1u(["v1"], [], {}, 10)


def test_empty_ballot_set_is_rejected():
    import pytest
    with pytest.raises(ValueError, match="At least one"):
        run_mes_add1u([], [ProjectInput("p1", 1)], {"p1": []}, 10)


def test_zero_budget_is_rejected():
    import pytest
    with pytest.raises(ValueError, match="positive integer"):
        run_mes_add1u(["v1"], [ProjectInput("p1", 1)], {"p1": ["v1"]}, 0)


def test_no_approval_edges_use_deterministic_affordable_completion():
    voters = ["v1", "v2"]
    projects = [ProjectInput("p1", 3), ProjectInput("p2", 2), ProjectInput("p3", 4)]
    result = run_mes_add1u(voters, projects, {}, 5)
    assert result.mes_selected_project_ids == []
    assert result.utilitarian_added_project_ids == ["p1", "p2"]
    assert result.selected_project_ids == ["p1", "p2"]
    assert result.total_cost == 5
    assert result.budget_left == 0
    assert result.voters_reached == 0
    assert result.approval_edges_total == 0
    assert result.approval_edge_coverage_pct == 0.0


def test_all_projects_over_budget_returns_empty_selection():
    voters = ["v1", "v2"]
    projects = [ProjectInput("p1", 11), ProjectInput("p2", 12)]
    result = run_mes_add1u(voters, projects, {"p1": ["v1"], "p2": ["v2"]}, 10)
    assert result.selected_project_ids == []
    assert result.total_cost == 0
    assert result.budget_left == 10
    assert result.voters_reached == 0

def test_equal_mes_ties_follow_stable_project_order():
    voters = ["v1"]
    projects = [ProjectInput("first", 1), ProjectInput("second", 1)]
    approvals = {"first": ["v1"], "second": ["v1"]}
    result = run_mes_add1u(voters, projects, approvals, 1)
    assert result.mes_selected_project_ids == ["first"]
    reversed_result = run_mes_add1u(voters, list(reversed(projects)), approvals, 1)
    assert reversed_result.mes_selected_project_ids == ["second"]
def test_sybil_ballots_can_change_allocation_without_identity_layer():
    # Threat-model test: the engine treats every distinct voter key as a ballot.
    projects = [ProjectInput("p0", 30), ProjectInput("p1", 30), ProjectInput("p2", 30)]
    voters, approvals = [], {"p0": [], "p1": [], "p2": []}
    for group, count in enumerate([40, 35, 25]):
        for index in range(count):
            voter = f"g{group}-v{index}"
            voters.append(voter)
            approvals[f"p{group}"].append(voter)
    baseline = run_mes_add1u(voters, projects, approvals, 60)
    attacked_voters = list(voters)
    attacked_approvals = {pid: list(ids) for pid, ids in approvals.items()}
    for index in range(11):
        voter = f"attacker-new-id-{index}"
        attacked_voters.append(voter)
        attacked_approvals["p2"].append(voter)
    attacked = run_mes_add1u(attacked_voters, projects, attacked_approvals, 60)
    assert baseline.selected_project_ids == ["p0", "p1"]
    assert attacked.selected_project_ids == ["p0", "p2"]
    assert attacked.total_cost == baseline.total_cost == 60

