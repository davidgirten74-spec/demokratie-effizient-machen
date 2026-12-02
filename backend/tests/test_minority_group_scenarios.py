from scripts.minority_group_scenarios import build_profile, group_reach


def test_minority_profiles_preserve_group_sizes():
    voters, majority, minority, projects, approvals, budget = build_profile(5, "baseline")
    assert len(voters) == 1000
    assert len(minority) == 50
    assert len(majority) == 950
    assert budget == 3000
    assert len({v for ids in approvals.values() for v in ids}) == 1000


def test_minority_group_reach_counts_each_voter_once():
    minority = ["m1", "m2", "m3"]
    approvals = {"MIN-A": ["m1", "m2"], "MIN-B": ["m2", "m3"]}
    pct, reached = group_reach(minority, approvals, {"MIN-A", "MIN-B"})
    assert reached == 3
    assert pct == 100.0


def test_small_minority_scenario_can_be_hidden_by_high_aggregate_reach():
    from scripts.minority_group_scenarios import run_scenarios
    rows = run_scenarios()
    small = next(r for r in rows if r["minority_share_pct"] == 1 and r["variant"] == "baseline")
    larger = next(r for r in rows if r["minority_share_pct"] == 30 and r["variant"] == "baseline")
    cross = next(r for r in rows if r["minority_share_pct"] == 20 and r["variant"] == "cross_support")
    assert small["overall_voter_reach_pct"] > 70
    assert small["minority_reach_pct"] == 0.0
    assert small["minority_project_count_selected"] == 0
    assert larger["minority_reach_pct"] == 100.0
    assert cross["minority_reach_pct"] == 100.0
