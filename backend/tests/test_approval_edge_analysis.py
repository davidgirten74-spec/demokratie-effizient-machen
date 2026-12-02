from scripts.analyze_approval_edge_coverage import assign_quartiles, summarize_groups


def test_quartiles_are_stable_and_cover_all_projects():
    rows = [
        {"project_id": "p3", "supporters": 40, "selected": True},
        {"project_id": "p1", "supporters": 10, "selected": False},
        {"project_id": "p4", "supporters": 30, "selected": True},
        {"project_id": "p2", "supporters": 20, "selected": False},
    ]
    assign_quartiles(rows, "supporters", "support_quartile")
    assert {row["project_id"]: row["support_quartile"] for row in rows} == {
        "p1": "Q1", "p2": "Q2", "p4": "Q3", "p3": "Q4"
    }


def test_group_edge_coverage_is_selected_edges_over_all_edges():
    rows = [
        {"support_quartile": "Q1", "supporters": 10, "selected": True},
        {"support_quartile": "Q1", "supporters": 30, "selected": False},
        {"support_quartile": "Q2", "supporters": 20, "selected": True},
    ]
    result = summarize_groups(rows, "support")
    assert result[0]["approval_edges"] == 40
    assert result[0]["selected_approval_edges"] == 10
    assert result[0]["edge_coverage_pct"] == 25.0
    assert result[1]["edge_coverage_pct"] == 100.0
