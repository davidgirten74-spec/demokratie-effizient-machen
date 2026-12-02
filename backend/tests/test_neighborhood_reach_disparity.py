import pytest
from scripts.analyze_neighborhood_reach_disparity import distribution_metrics, analyze_rows


def test_distribution_metrics_match_hand_calculation():
    result = distribution_metrics([10.0, 20.0, 30.0], [1, 2, 1])
    assert result["unweighted_mean_pct"] == 20.0
    assert result["weighted_mean_pct"] == 20.0
    assert result["min_pct"] == 10.0
    assert result["max_pct"] == 30.0
    assert result["range_pp"] == 20.0


def test_missing_assignment_is_excluded_from_group_spread():
    rows = [
        {"dataset": "X", "neighborhood": "A", "voters": "10", "mes_reach_pct": "90", "historical_reach_pct": "80", "missing_assignment": "False"},
        {"dataset": "X", "neighborhood": "B", "voters": "10", "mes_reach_pct": "100", "historical_reach_pct": "90", "missing_assignment": "False"},
        {"dataset": "X", "neighborhood": "[ohne Angabe]", "voters": "5", "mes_reach_pct": "20", "historical_reach_pct": "10", "missing_assignment": "True"},
    ]
    result = analyze_rows(rows)[0]
    assert result["known_neighborhoods"] == 2
    assert result["voters_in_known_neighborhoods"] == 20
    assert result["mes_range_pp"] == 10.0


def test_distribution_metrics_reject_mismatched_weights():
    with pytest.raises(ValueError):
        distribution_metrics([10, 20], [1])
