"""Independent definitions for voter reach and approval-edge coverage."""
from collections.abc import Mapping, Sequence


def calculate_participation_metrics(
    voter_ids: Sequence[str],
    approvals: Mapping[str, Sequence[str]],
    selected_project_ids: Sequence[str],
) -> dict[str, int | float]:
    """Calculate reach and edge coverage from the frozen ballot profile.

    Reach counts each voter once if they approved at least one selected project.
    Edge coverage counts selected approvals divided by all approvals (edges).
    """
    voters = set(voter_ids)
    if len(voters) != len(voter_ids):
        raise ValueError("Voter IDs must be unique.")
    selected = set(selected_project_ids)
    reached: set[str] = set()
    loads = {voter: 0 for voter in voters}
    total_edges = 0
    selected_edges = 0

    for project_id, supporters in approvals.items():
        supporter_set = set(supporters)
        if len(supporter_set) != len(supporters):
            raise ValueError("Approval edges must be unique per project.")
        if not supporter_set <= voters:
            raise ValueError("Approvals contain unknown voters.")
        total_edges += len(supporter_set)
        if project_id in selected:
            selected_edges += len(supporter_set)
            reached.update(supporter_set)
            for voter in supporter_set:
                loads[voter] += 1

    voter_count = len(voters)
    return {
        "voters_reached": len(reached),
        "voter_reach_pct": 100.0 * len(reached) / voter_count if voter_count else 0.0,
        "approval_edges_total": total_edges,
        "approval_edges_selected": selected_edges,
        "approval_edge_coverage_pct": 100.0 * selected_edges / total_edges if total_edges else 0.0,
        "max_selected_projects_on_one_ballot": max(loads.values(), default=0),
    }
