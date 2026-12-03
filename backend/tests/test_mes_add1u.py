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
def test_selective_and_overinclusive_approval_strategies_can_change_selection():
    ballots = {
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
    projects = [ProjectInput("p0",19),ProjectInput("p1",22),ProjectInput("p2",15),ProjectInput("p3",34)]
    def allocate(profile):
        approvals={p.project_id:[v for v in profile if p.project_id in profile[v]] for p in projects}
        return run_mes_add1u(list(profile),projects,approvals,73)
    baseline=allocate(ballots)
    selective={v:list(ps) for v,ps in ballots.items()}
    for voter in ("v0","v1","v3","v8"): selective[voter].remove("p3")
    over={v:list(ps) for v,ps in ballots.items()}
    for voter in ("v5","v6","v7","v8","v9"):
        if "p1" not in over[voter]: over[voter].append("p1")
    assert baseline.selected_project_ids == ["p3","p0","p2"]
    assert allocate(selective).selected_project_ids == ["p0","p1","p2"]
    assert allocate(over).selected_project_ids == ["p1","p0","p2"]
def test_coordinated_existing_voter_coalition_can_change_selected_projects():
    projects=[ProjectInput("p0",30),ProjectInput("p1",30),ProjectInput("p2",30)]
    voters=[]
    approvals={"p0":[],"p1":[],"p2":[]}
    for group,count in enumerate([40,35,25]):
        for index in range(count):
            voter=f"g{group}-v{index}"
            voters.append(voter)
            approvals[f"p{group}"].append(voter)
    baseline=run_mes_add1u(voters,projects,approvals,60)
    coordinated={pid:list(ids) for pid,ids in approvals.items()}
    for voter in approvals["p1"][:6]:
        coordinated["p1"].remove(voter)
        coordinated["p2"].append(voter)
    result=run_mes_add1u(voters,projects,coordinated,60)
    assert baseline.selected_project_ids == ["p0","p1"]
    assert result.selected_project_ids == ["p0","p2"]
    assert result.total_cost == baseline.total_cost == 60
def test_splitting_one_project_into_two_subprojects_can_change_selection():
    ballots={"v0":["p0","p2","p3"],"v1":["p1"],"v2":["p0","p2"],"v3":["p2","p3"],
    "v4":["p0","p3"],"v5":["p0","p3"],"v6":["p0","p1","p3"],"v7":["p0","p3"],
    "v8":[],"v9":[],"v10":["p3"],"v11":[],"v12":["p3"],"v13":["p0"],"v14":["p1"],
    "v15":["p2","p3"],"v16":[],"v17":["p1"],"v18":["p0","p3"],"v19":["p0","p2"],
    "v20":["p3"],"v21":[],"v22":["p2"],"v23":["p0","p3"],"v24":["p2","p3"],
    "v25":["p0","p1"],"v26":["p0","p2"],"v27":["p0"],"v28":["p0","p1"],"v29":[]}
    voters=list(ballots)
    original=[ProjectInput("p0",23),ProjectInput("p1",26),ProjectInput("p2",27),ProjectInput("p3",32)]
    original_approvals={p.project_id:[v for v in voters if p.project_id in ballots[v]] for p in original}
    baseline=run_mes_add1u(voters,original,original_approvals,90)
    split=[ProjectInput("p0",23),ProjectInput("p2",27),ProjectInput("p3",32),ProjectInput("p1a",13),ProjectInput("p1b",13)]
    split_ballots={v:[p for p in ballot if p!="p1"]+(["p1a","p1b"] if "p1" in ballot else []) for v,ballot in ballots.items()}
    split_approvals={p.project_id:[v for v in voters if p.project_id in split_ballots[v]] for p in split}
    split_result=run_mes_add1u(voters,split,split_approvals,90)
    assert baseline.selected_project_ids==["p0","p3","p2"]
    assert split_result.selected_project_ids==["p0","p3","p1a","p1b"]
    assert baseline.total_cost==82 and split_result.total_cost==81
def test_merging_two_projects_changes_selection_when_supporters_are_unioned():
    ballots={"v0":["p0"],"v1":["p1","p3"],"v2":["p2","p3"],"v3":["p0","p3"],"v4":["p2"],
    "v5":["p1"],"v6":[],"v7":["p1"],"v8":["p3"],"v9":["p3"],"v10":["p1"],
    "v11":["p1","p2"],"v12":["p0","p3"],"v13":["p2"],"v14":["p1"],
    "v15":["p0","p3"],"v16":["p0","p2"],"v17":["p1","p3"],"v18":["p1","p3"],
    "v19":["p2"],"v20":["p1"],"v21":["p1"],"v22":["p0","p1","p2"],"v23":["p1"],
    "v24":[],"v25":[],"v26":["p0"],"v27":["p1","p3"],"v28":[],"v29":[],
    "v30":["p1","p3"],"v31":["p0","p3"],"v32":["p1","p2"],"v33":[],"v34":[]}
    voters=list(ballots)
    separate=[ProjectInput("p0",14),ProjectInput("p1",17),ProjectInput("p2",10),ProjectInput("p3",10)]
    separate_approvals={p.project_id:[v for v in voters if p.project_id in ballots[v]] for p in separate}
    before=run_mes_add1u(voters,separate,separate_approvals,45)
    merged=[ProjectInput("p2",10),ProjectInput("p3",10),ProjectInput("p0+p1",31)]
    merged_ballots={v:[p for p in ps if p not in ("p0","p1")]+(["p0+p1"] if "p0" in ps or "p1" in ps else []) for v,ps in ballots.items()}
    merged_approvals={p.project_id:[v for v in voters if p.project_id in merged_ballots[v]] for p in merged}
    after=run_mes_add1u(voters,merged,merged_approvals,45)
    assert before.selected_project_ids==["p1","p3","p2"]
    assert after.selected_project_ids==["p3","p0+p1"]
    assert before.total_cost==37 and after.total_cost==41
def test_medium_portfolio_scale_is_reproducible_and_within_budget():
    import random
    voters=[f"v{i:04d}" for i in range(500)]
    rng=random.Random(2701)
    projects=[ProjectInput(f"p{i:03d}",rng.randint(100,900)) for i in range(30)]
    approvals={p.project_id:[] for p in projects}
    for i,p in enumerate(projects): approvals[p.project_id].append(voters[i])
    for voter in voters:
        for project in projects:
            if rng.random()<0.18 and voter not in approvals[project.project_id]:
                approvals[project.project_id].append(voter)
    first=run_mes_add1u(voters,projects,approvals,9000)
    second=run_mes_add1u(voters,projects,approvals,9000)
    assert first.selected_project_ids==second.selected_project_ids
    assert first.total_cost==second.total_cost
    assert first.total_cost<=9000

def test_versioned_adversarial_fixture_catalog_is_complete_and_linked():
    import json
    from pathlib import Path

    fixture_path = Path(__file__).parent / "fixtures" / "adversarial_scenarios.json"
    catalog = json.loads(fixture_path.read_text(encoding="utf-8"))
    scenarios = catalog["scenarios"]

    assert catalog["schema_version"] == "1.0"
    assert len(scenarios) == 7
    assert len({scenario["id"] for scenario in scenarios}) == len(scenarios)

    source = Path(__file__).read_text(encoding="utf-8")
    repository_root = Path(__file__).resolve().parents[2]
    for scenario in scenarios:
        assert scenario["budget"] > 0
        assert scenario["voters_baseline"] > 0
        assert scenario["expected_baseline"] != scenario["expected_manipulated"]
        assert scenario["regression_test"] in source
        assert (repository_root / scenario["runner"]).is_file()
        assert all(cost > 0 for _, cost in scenario["projects"])


def test_small_project_cost_estimation_change_can_change_selection():
    ballots = {
        "v0": ["p0", "p2", "p3"], "v1": ["p1"], "v2": ["p0", "p2"],
        "v3": ["p2", "p3"], "v4": ["p0", "p3"], "v5": ["p0", "p3"],
        "v6": ["p0", "p1", "p3"], "v7": ["p0", "p3"], "v8": [],
        "v9": [], "v10": ["p3"], "v11": [], "v12": ["p3"],
        "v13": ["p0"], "v14": ["p1"], "v15": ["p2", "p3"],
        "v16": [], "v17": ["p1"], "v18": ["p0", "p3"],
        "v19": ["p0", "p2"], "v20": ["p3"], "v21": [],
        "v22": ["p2"], "v23": ["p0", "p3"], "v24": ["p2", "p3"],
        "v25": ["p0", "p1"], "v26": ["p0", "p2"], "v27": ["p0"],
        "v28": ["p0", "p1"], "v29": [],
    }
    voters = list(ballots)

    def allocate(p1_cost):
        projects = [
            ProjectInput("p0", 23), ProjectInput("p1", p1_cost),
            ProjectInput("p2", 27), ProjectInput("p3", 32),
        ]
        approvals = {
            project.project_id: [
                voter for voter in voters if project.project_id in ballots[voter]
            ]
            for project in projects
        }
        return run_mes_add1u(voters, projects, approvals, 90)

    lower_cost = allocate(22)
    higher_cost = allocate(23)
    assert lower_cost.selected_project_ids == ["p0", "p3", "p1"]
    assert higher_cost.selected_project_ids == ["p0", "p3", "p2"]
