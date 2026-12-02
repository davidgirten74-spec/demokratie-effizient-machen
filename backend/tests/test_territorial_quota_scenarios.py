from scripts.territorial_quota_scenarios import build_profile, apply_territorial_minimum, evaluate
from app.services.mes_add1u import run_mes_add1u


def test_territorial_minimum_selects_one_project_per_district_when_affordable():
    voters, groups, projects, approvals, budget = build_profile({"A": 70, "B": 20, "C": 10})
    baseline = run_mes_add1u(voters, projects, approvals, budget)
    selected, spent, unmet = apply_territorial_minimum(list(groups), projects, approvals, baseline.selected_project_ids, budget)
    assert not unmet
    assert spent <= budget
    assert all(any(pid.startswith(f"{district}-") for pid in selected) for district in groups)


def test_territorial_scenario_reports_group_reach_changes():
    rows = evaluate({"A": 70, "B": 20, "C": 10})
    by_district = {row["district"]: row for row in rows}
    assert by_district["A"]["baseline_reach_pct"] == 80.0
    assert by_district["B"]["baseline_reach_pct"] == 80.0
    assert by_district["C"]["baseline_reach_pct"] == 0.0
    assert by_district["B"]["quota_reach_pct"] == 80.0
    assert by_district["C"]["quota_reach_pct"] == 80.0
