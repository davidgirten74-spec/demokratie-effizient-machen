import random
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, insert, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_db, sqlite_write_lock
from app.models import Process, Project, Ballot, Approval
from app.schemas.process import ProcessCreate, ProcessRead, ProjectCreate, ProjectBulkCreate, ProjectRead, BallotCreate

router = APIRouter()


@router.post("", response_model=ProcessRead, status_code=201, dependencies=[Depends(sqlite_write_lock)])
def create_process(payload: ProcessCreate, db: Session = Depends(get_db)):
    item = Process(
        id=str(uuid4()), title=payload.title, description=payload.description,
        budget=payload.budget, currency=payload.currency, status="draft"
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("", response_model=list[ProcessRead])
def list_processes(db: Session = Depends(get_db)):
    return db.scalars(select(Process).order_by(Process.created_at.desc())).all()


@router.get("/{process_id}", response_model=ProcessRead)
def get_process(process_id: str, db: Session = Depends(get_db)):
    item = db.get(Process, process_id)
    if item is None:
        raise HTTPException(404, "Process not found")
    return item


@router.post("/{process_id}/projects", response_model=ProjectRead, status_code=201, dependencies=[Depends(sqlite_write_lock)])
def create_project(process_id: str, payload: ProjectCreate, db: Session = Depends(get_db)):
    process = db.get(Process, process_id)
    if process is None:
        raise HTTPException(404, "Process not found")
    if process.status != "draft":
        raise HTTPException(409, "Projects can only be added while draft")
    existing_titles = db.scalars(
        select(Project.title).where(Project.process_id == process_id)
    ).all()
    if any(title.strip().casefold() == payload.title.strip().casefold() for title in existing_titles):
        raise HTTPException(422, "Project title already exists in this process")
    project = Project(
        id=str(uuid4()), process_id=process_id, title=payload.title,
        description=payload.description, cost=payload.cost, category=payload.category,
        size_class=payload.size_class, position=len(process.projects)
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.post("/{process_id}/projects/bulk", response_model=list[ProjectRead], status_code=201, dependencies=[Depends(sqlite_write_lock)])
def create_projects_bulk(process_id: str, payload: ProjectBulkCreate, db: Session = Depends(get_db)):
    """Atomically add up to 100 validated projects to a draft process."""
    process = db.get(Process, process_id)
    if process is None:
        raise HTTPException(404, "Process not found")
    if process.status != "draft":
        raise HTTPException(409, "Projects can only be added while draft")

    titles = [item.title.strip().casefold() for item in payload.projects]
    if len(titles) != len(set(titles)):
        raise HTTPException(422, "Bulk import contains duplicate project titles")
    existing_titles = {
        title.strip().casefold()
        for title in db.scalars(select(Project.title).where(Project.process_id == process_id)).all()
    }
    duplicates = sorted(set(titles) & existing_titles)
    if duplicates:
        raise HTTPException(422, "Project title already exists in this process: " + ", ".join(duplicates))

    first_position = db.scalar(
        select(func.count(Project.id)).where(Project.process_id == process_id)
    ) or 0
    projects = [
        Project(
            id=str(uuid4()), process_id=process_id, title=item.title.strip(),
            description=item.description.strip(), cost=item.cost, category=item.category,
            size_class=item.size_class, position=first_position + index,
        )
        for index, item in enumerate(payload.projects)
    ]
    try:
        db.add_all(projects)
        db.commit()
        for project in projects:
            db.refresh(project)
    except Exception:
        db.rollback()
        raise
    return projects


@router.post("/{process_id}/projects/generate")
def generate_project_suggestions(
    process_id: str,
    count: int = Query(default=24, ge=1, le=100),
    seed: int | None = Query(default=None),
    db: Session = Depends(get_db),
):
    """Return a varied, reproducible project package for review; do not persist it."""
    from app.services.project_generator import generate_project_suggestions as build_suggestions

    process = db.get(Process, process_id)
    if process is None:
        raise HTTPException(404, "Process not found")
    if process.status != "draft":
        raise HTTPException(409, "Projects can only be generated while draft")
    actual_seed = seed if seed is not None else random.SystemRandom().randrange(1, 2**31)
    existing_titles = db.scalars(
        select(Project.title).where(Project.process_id == process_id)
    ).all()
    try:
        suggestions = build_suggestions(count=count, seed=actual_seed, existing_titles=existing_titles)
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    return {
        "seed": actual_seed,
        "synthetic_suggestions": True,
        "projects": suggestions,
        "notice": "Generated demo proposals and costs are illustrative assumptions; review them before importing.",
    }


@router.get("/{process_id}/projects", response_model=list[ProjectRead])
def list_projects(process_id: str, db: Session = Depends(get_db)):
    if db.get(Process, process_id) is None:
        raise HTTPException(404, "Process not found")
    return db.scalars(
        select(Project).where(Project.process_id == process_id).order_by(Project.position)
    ).all()


@router.post("/{process_id}/open", response_model=ProcessRead, dependencies=[Depends(sqlite_write_lock)])
def open_process(process_id: str, db: Session = Depends(get_db)):
    process = db.get(Process, process_id)
    if process is None:
        raise HTTPException(404, "Process not found")
    if process.status != "draft":
        raise HTTPException(409, "Only draft processes can be opened")
    if not process.projects:
        raise HTTPException(409, "Add at least one project before opening")
    process.status = "open"
    db.commit()
    db.refresh(process)
    return process


@router.post("/{process_id}/ballots", status_code=201, dependencies=[Depends(sqlite_write_lock)])
def submit_ballot(process_id: str, payload: BallotCreate, db: Session = Depends(get_db)):
    process = db.get(Process, process_id)
    if process is None:
        raise HTTPException(404, "Process not found")
    if process.status != "open":
        raise HTTPException(409, "Ballots accepted only while open")
    if payload.voter_key.upper().startswith("SIM-"):
        raise HTTPException(422, "SIM- is reserved for generated simulation ballots")
    if len(set(payload.approved_project_ids)) != len(payload.approved_project_ids):
        raise HTTPException(422, "Duplicate project IDs in ballot")
    valid_ids = set(db.scalars(select(Project.id).where(
        Project.process_id == process_id,
        Project.id.in_(payload.approved_project_ids)
    )).all())
    if valid_ids != set(payload.approved_project_ids):
        raise HTTPException(422, "Ballot contains unknown project IDs")

    ballot = Ballot(
        id=str(uuid4()), process_id=process_id, voter_key=payload.voter_key,
        approvals=[Approval(project_id=pid) for pid in payload.approved_project_ids]
    )
    db.add(ballot)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "A ballot already exists for this voter in this process")
    return {"status": "accepted", "ballot_id": ballot.id, "simulated": False}


@router.post("/{process_id}/simulate", dependencies=[Depends(sqlite_write_lock)])
def simulate_ballots(
    process_id: str,
    count: int = Query(default=1000, ge=1, le=10000),
    approval_probability: float = Query(default=0.25, ge=0.05, le=0.95),
    seed: int | None = Query(default=None),
    db: Session = Depends(get_db),
):
    """Create up to 10,000 synthetic ballots with bounded Python memory.

    Ballots and approvals are inserted with Core executemany in small chunks.
    One transaction preserves all-or-nothing behavior; no ORM object graph for
    every ballot/approval is built or retained in the Session.
    """
    process = db.get(Process, process_id)
    if process is None:
        raise HTTPException(404, "Process not found")
    if process.status != "open":
        raise HTTPException(409, "Simulation is available only while the process is open")
    projects = db.scalars(
        select(Project.id).where(Project.process_id == process_id).order_by(Project.position)
    ).all()
    if not projects:
        raise HTTPException(409, "No projects are available for this process")

    actual_seed = seed if seed is not None else random.SystemRandom().randrange(1, 2**31)
    rng = random.Random(actual_seed)
    existing_simulated = db.scalar(
        select(func.count(Ballot.id)).where(
            Ballot.process_id == process_id, Ballot.voter_key.like("SIM-%")
        )
    ) or 0
    seed_tag = f"{actual_seed & ((1 << 64) - 1):016x}"
    approval_edges = 0
    batch_size = 250

    try:
        for offset in range(0, count, batch_size):
            ballot_rows = []
            approval_rows = []
            batch_count = min(batch_size, count - offset)
            for batch_index in range(batch_count):
                selected = [project_id for project_id in projects if rng.random() < approval_probability]
                if not selected:
                    selected = [rng.choice(projects)]
                ballot_id = str(uuid4())
                global_index = existing_simulated + offset + batch_index
                ballot_rows.append({
                    "id": ballot_id,
                    "process_id": process_id,
                    "voter_key": f"SIM-{seed_tag}-{global_index:012d}",
                })
                approval_rows.extend(
                    {"ballot_id": ballot_id, "project_id": project_id}
                    for project_id in selected
                )
            db.execute(Ballot.__table__.insert(), ballot_rows)
            if approval_rows:
                db.execute(Approval.__table__.insert(), approval_rows)
            approval_edges += len(approval_rows)
            # Drop each bounded chunk before constructing the next one.
            del ballot_rows, approval_rows
        db.commit()
    except Exception:
        db.rollback()
        raise

    total = db.scalar(select(func.count(Ballot.id)).where(Ballot.process_id == process_id)) or 0
    return {
        "status": "simulation_completed",
        "seed": actual_seed,
        "simulated_ballots_added": count,
        "approval_edges_added": approval_edges,
        "total_ballots_now": total,
        "batch_size": batch_size,
        "notice": "All generated ballots are synthetic and marked with the reserved SIM- prefix.",
    }

@router.get("/{process_id}/results")
def process_results(process_id: str, db: Session = Depends(get_db)):
    process = db.get(Process, process_id)
    if process is None:
        raise HTTPException(404, "Process not found")

    total_ballots = db.scalar(
        select(func.count(Ballot.id)).where(Ballot.process_id == process_id)
    ) or 0
    simulated_ballots = db.scalar(
        select(func.count(Ballot.id)).where(
            Ballot.process_id == process_id, Ballot.voter_key.like("SIM-%")
        )
    ) or 0
    real_ballots = total_ballots - simulated_ballots

    all_counts = db.execute(
        select(Approval.project_id, func.count(Approval.id))
        .join(Ballot, Ballot.id == Approval.ballot_id)
        .where(Ballot.process_id == process_id)
        .group_by(Approval.project_id)
    ).all()
    real_counts = db.execute(
        select(Approval.project_id, func.count(Approval.id))
        .join(Ballot, Ballot.id == Approval.ballot_id)
        .where(
            Ballot.process_id == process_id,
            ~Ballot.voter_key.like("SIM-%"),
        )
        .group_by(Approval.project_id)
    ).all()
    all_map = {project_id: count for project_id, count in all_counts}
    real_map = {project_id: count for project_id, count in real_counts}

    projects = db.scalars(
        select(Project).where(Project.process_id == process_id).order_by(Project.position)
    ).all()
    total_edges = sum(all_map.values())
    real_edges = sum(real_map.values())
    requested_cost = sum((p.cost for p in projects), start=0)
    project_rows = []
    for project in projects:
        approvals = all_map.get(project.id, 0)
        real_approvals = real_map.get(project.id, 0)
        project_rows.append({
            "id": project.id,
            "title": project.title,
            "description": project.description,
            "cost": float(project.cost),
            "category": project.category,
            "size_class": project.size_class,
            "approvals": approvals,
            "real_approvals": real_approvals,
            "approval_share_percent": round(100 * approvals / total_ballots, 2) if total_ballots else 0,
            "real_approval_share_percent": round(100 * real_approvals / real_ballots, 2) if real_ballots else 0,
        })

    import json
    from app.models import AuditRun
    audit = db.scalar(select(AuditRun).where(AuditRun.process_id == process_id))
    allocation = json.loads(audit.result_json) if audit is not None else None

    return {
        "process_id": process.id,
        "title": process.title,
        "status": process.status,
        "budget": float(process.budget),
        "currency": process.currency,
        "project_count": len(projects),
        "total_ballots": total_ballots,
        "real_ballots": real_ballots,
        "simulated_ballots": simulated_ballots,
        "reach_ballots": total_ballots,
        "real_reach_ballots": real_ballots,
        "approval_edges": total_edges,
        "real_approval_edges": real_edges,
        "requested_project_volume": float(requested_cost),
        "budget_minus_requested_volume": float(process.budget - requested_cost),
        "allocation_status": "calculated" if allocation is not None else "not_run",
        "allocation_notice": None if allocation is not None else "MES+ADD1U has not been calculated for this process.",
        "allocation": allocation,
        "allocation_audit": ({
            "audit_run_id": audit.id,
            "algorithm_id": audit.algorithm_id,
            "algorithm_version": audit.algorithm_version,
            "snapshot_sha256": audit.snapshot_sha256,
            "result_sha256": audit.result_sha256,
        } if audit is not None else None),
        "projects": project_rows,
    }


@router.post("/{process_id}/close", response_model=ProcessRead, dependencies=[Depends(sqlite_write_lock)])
def close_process(process_id: str, db: Session = Depends(get_db)):
    process = db.get(Process, process_id)
    if process is None:
        raise HTTPException(404, "Process not found")
    if process.status != "open":
        raise HTTPException(409, "Only open processes can be closed")
    process.status = "closed"
    db.commit()
    db.refresh(process)
    return process


@router.post("/{process_id}/result", dependencies=[Depends(sqlite_write_lock)])
def calculate_result(process_id: str, db: Session = Depends(get_db)):
    """Freeze a closed ballot set, calculate MES+ADD1U once, and persist hashes."""
    import hashlib
    import json
    from decimal import Decimal
    from app.models import AuditRun
    from app.services.mes_add1u import (
        ALGORITHM_ID, ALGORITHM_VERSION, ALGORITHM_REFERENCE,
        ProjectInput, get_execution_metadata, run_mes_add1u,
    )

    process = db.get(Process, process_id)
    if process is None:
        raise HTTPException(status_code=404, detail="Process not found")
    if process.status != "closed":
        raise HTTPException(status_code=409, detail="Results can only be calculated for a closed process")

    existing = db.scalar(select(AuditRun).where(AuditRun.process_id == process_id))
    if existing is not None:
        return {
            "audit_run_id": existing.id, "algorithm_id": existing.algorithm_id,
            "algorithm_version": existing.algorithm_version,
            "snapshot_sha256": existing.snapshot_sha256, "result_sha256": existing.result_sha256,
            "result": json.loads(existing.result_json), "reused_existing_run": True,
        }

    project_rows = db.scalars(
        select(Project).where(Project.process_id == process_id).order_by(Project.position, Project.id)
    ).all()
    ballot_rows = db.scalars(
        select(Ballot).where(Ballot.process_id == process_id).order_by(Ballot.voter_key)
    ).all()
    budget_decimal = Decimal(process.budget)
    if budget_decimal != budget_decimal.to_integral_value():
        raise HTTPException(status_code=422, detail="MES+ADD1U requires whole currency units; process budget has decimals")
    for project in project_rows:
        value = Decimal(project.cost)
        if value != value.to_integral_value():
            raise HTTPException(status_code=422, detail=f"Project '{project.id}' cost must be a whole currency unit")
    simulated_ballot_count = sum(ballot.voter_key.upper().startswith("SIM-") for ballot in ballot_rows)
    manual_ballot_count = len(ballot_rows) - simulated_ballot_count
    if simulated_ballot_count and manual_ballot_count:
        raise HTTPException(
            status_code=409,
            detail=(
                "Manual test ballots and synthetic SIM- ballots cannot be mixed in one allocation. "
                "Create separate demo processes for each ballot source."
            ),
        )
    ballot_source = "synthetic_simulation" if simulated_ballot_count else "manual_test"
    voter_ids = [ballot.voter_key for ballot in ballot_rows]
    if not voter_ids:
        raise HTTPException(status_code=409, detail="At least one ballot is required to calculate MES+ADD1U")

    project_ids = [project.id for project in project_rows]
    approvals = {pid: [] for pid in project_ids}
    ballot_snapshot = []
    for ballot in ballot_rows:
        approved_ids = sorted(approval.project_id for approval in ballot.approvals)
        ballot_snapshot.append({"voter_key": ballot.voter_key, "approved_project_ids": approved_ids})
        for pid in approved_ids:
            approvals[pid].append(ballot.voter_key)
    projects = [ProjectInput(project_id=p.id, cost=int(Decimal(p.cost))) for p in project_rows]
    snapshot = {
        "schema": "demokratie-efficient-audit-snapshot-v1",
        "algorithm": {
            "id": ALGORITHM_ID, "version": ALGORITHM_VERSION, "reference": ALGORITHM_REFERENCE,
            "parameters": {
                "budget_currency_units": int(budget_decimal), "currency": process.currency,
                "project_order_rule": "creation_order_position_ascending",
                "ballot_order_rule": "voter_key_ascending",
                "tie_break_rule": "stable_input_order",
            },
        },
        "process": {"id": process.id, "title": process.title, "description": process.description,
                    "budget": int(budget_decimal), "currency": process.currency, "status": process.status},
        "project_order_rule": "creation_order_position_ascending",
        "projects": [{"id": p.id, "position": p.position, "title": p.title,
                      "description": p.description, "cost": int(Decimal(p.cost)),
                      "category": p.category, "size_class": p.size_class} for p in project_rows],
        "ballots": ballot_snapshot,
        "ballot_source": {
            "classification": ballot_source,
            "manual_test_ballots": manual_ballot_count,
            "synthetic_simulation_ballots": simulated_ballot_count,
            "mixed_sources_allowed": False,
        },
    }
    snapshot_json = json.dumps(snapshot, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    snapshot_hash = hashlib.sha256(snapshot_json.encode("utf-8")).hexdigest()
    try:
        outcome = run_mes_add1u(voter_ids=voter_ids, projects=projects,
                                approvals=approvals, budget=int(budget_decimal))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=f"MES+ADD1U engine unavailable: {exc}")

    result = {
        "algorithm_reference": ALGORITHM_REFERENCE, "algorithm_id": ALGORITHM_ID,
        "algorithm_version": ALGORITHM_VERSION, "currency": process.currency,
        "budget": int(budget_decimal),
        "ballot_source": {
            "classification": ballot_source,
            "manual_test_ballots": manual_ballot_count,
            "synthetic_simulation_ballots": simulated_ballot_count,
            "mixed_sources_allowed": False,
        },
        "execution": get_execution_metadata(),
        "parameters": {
            "project_order_rule": "creation_order_position_ascending",
            "ballot_order_rule": "voter_key_ascending",
            "tie_break_rule": "stable_input_order",
            "money_unit": "integer_currency_units",
        },
        "selected_project_ids": outcome.selected_project_ids,
        "mes_selected_project_ids": outcome.mes_selected_project_ids,
        "utilitarian_added_project_ids": outcome.utilitarian_added_project_ids,
        "add1_rounds": outcome.add1_rounds, "virtual_budget": outcome.virtual_budget,
        "total_cost": outcome.total_cost, "budget_left": outcome.budget_left,
        "budget_utilization_pct": outcome.budget_utilization_pct,
        "voters": outcome.voters, "voters_reached": outcome.voters_reached,
        "voter_reach_pct": outcome.voter_reach_pct,
        "approval_edges_total": outcome.approval_edges_total,
        "approval_edges_selected": outcome.approval_edges_selected,
        "approval_edge_coverage_pct": outcome.approval_edge_coverage_pct,
        "max_selected_projects_on_one_ballot": outcome.max_selected_projects_on_one_ballot,
        "projects": outcome.projects,
    }
    result_json = json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    result_hash = hashlib.sha256(result_json.encode("utf-8")).hexdigest()
    audit = AuditRun(
        id=str(uuid4()), process_id=process_id, algorithm_id=ALGORITHM_ID,
        algorithm_version=ALGORITHM_VERSION, snapshot_json=snapshot_json,
        snapshot_sha256=snapshot_hash, result_sha256=result_hash, result_json=result_json,
    )
    db.add(audit)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing = db.scalar(select(AuditRun).where(AuditRun.process_id == process_id))
        if existing is None:
            raise
        return {
            "audit_run_id": existing.id, "algorithm_id": existing.algorithm_id,
            "algorithm_version": existing.algorithm_version,
            "snapshot_sha256": existing.snapshot_sha256, "result_sha256": existing.result_sha256,
            "result": json.loads(existing.result_json), "reused_existing_run": True,
        }
    return {
        "audit_run_id": audit.id, "algorithm_id": ALGORITHM_ID,
        "algorithm_version": ALGORITHM_VERSION, "snapshot_sha256": snapshot_hash,
        "result_sha256": result_hash, "result": result, "reused_existing_run": False,
    }


@router.get("/{process_id}/audit")
def get_audit(process_id: str, db: Session = Depends(get_db)):
    import hashlib
    import json
    from app.models import AuditRun
    if db.get(Process, process_id) is None:
        raise HTTPException(status_code=404, detail="Process not found")
    audit = db.scalar(select(AuditRun).where(AuditRun.process_id == process_id))
    if audit is None:
        raise HTTPException(status_code=404, detail="No audit result exists for this process")
    snapshot, result = json.loads(audit.snapshot_json), json.loads(audit.result_json)
    snapshot_canonical = json.dumps(snapshot, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    result_canonical = json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return {
        "audit_run_id": audit.id, "process_id": audit.process_id,
        "algorithm_id": audit.algorithm_id, "algorithm_version": audit.algorithm_version,
        "snapshot_sha256": audit.snapshot_sha256, "result_sha256": audit.result_sha256,
        "integrity": {
            "snapshot_hash_valid": hashlib.sha256(snapshot_canonical.encode("utf-8")).hexdigest() == audit.snapshot_sha256,
            "result_hash_valid": hashlib.sha256(result_canonical.encode("utf-8")).hexdigest() == audit.result_sha256,
        },
        "snapshot": snapshot, "result": result, "created_at": audit.created_at.isoformat(),
    }
