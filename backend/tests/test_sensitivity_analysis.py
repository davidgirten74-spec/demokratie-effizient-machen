from scripts.parameter_sensitivity_analysis import (
    build_baseline,
    jaccard,
    perturb_approvals,
    perturb_costs,
)


def test_sensitivity_baseline_and_cost_perturbations_are_reproducible():
    first = build_baseline(12345)
    second = build_baseline(12345)
    assert first == second

    voters, projects, approvals, _ = first
    assert perturb_costs(projects, 5, "up", 777) == perturb_costs(projects, 5, "up", 777)
    changed_a, count_a = perturb_approvals(voters, projects, approvals, 5, 888)
    changed_b, count_b = perturb_approvals(voters, projects, approvals, 5, 888)
    assert changed_a == changed_b
    assert count_a == count_b


def test_jaccard_selection_overlap_handles_identical_and_disjoint_sets():
    assert jaccard({"a", "b"}, {"a", "b"}) == 1.0
    assert jaccard({"a"}, {"b"}) == 0.0
    assert jaccard(set(), set()) == 1.0
