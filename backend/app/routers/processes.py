import random
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Process, Project, Ballot, Approval
from app.schemas.process import ProcessCreate, ProcessRead, ProjectCreate, ProjectRead, BallotCreate

router = APIRouter()


@router.post("", response_model=ProcessRead, status_code=201)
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


@router.post("/{process_id}/projects", response_model=ProjectRead, status_code=201)
def create_project(process_id: str, payload: ProjectCreate, db: Session = Depends(get_db)):
    process = db.get(Process, process_id)
    if process is None:
        raise HTTPException(404, "Process not found")
    if process.status != "draft":
        raise HTTPException(409, "Projects can only be added while draft")
    project = Project(
        id=str(uuid4()), process_id=process_id, title=payload.title,
        description=payload.description, cost=payload.cost, position=len(process.projects)
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.get("/{process_id}/projects", response_model=list[ProjectRead])
def list_projects(process_id: str, db: Session = Depends(get_db)):
    if db.get(Process, process_id) is None:
        raise HTTPException(404, "Process not found")
    return db.scalars(
        select(Project).where(Project.process_id == process_id).order_by(Project.position)
    ).all()


@router.post("/{process_id}/open", response_model=ProcessRead)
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


@router.post("/{process_id}/ballots", status_code=201)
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


@router.post("/{process_id}/simulate")
def simulate_ballots(
    process_id: str,
    count: int = Query(default=1000, ge=1, le=5000),
    approval_probability: float = Query(default=0.25, ge=0.05, le=0.95),
    db: Session = Depends(get_db),
):
    """Create clearly marked synthetic ballots in one database transaction."""
    process = db.get(Process, process_id)
    if process is None:
        raise HTTPException(404, "Process not found")
    if process.status != "open":
        raise HTTPException(409, "Simulation is available only while the process is open")
    projects = db.scalars(
        select(Project).where(Project.process_id == process_id).order_by(Project.position)
    ).all()
    if not projects:
        raise HTTPException(409, "No projects are available for this process")

    rng = random.Random()
    ballots = []
    approval_edges = 0
    for _ in range(count):
        selected = [p.id for p in projects if rng.random() < approval_probability]
        if not selected:
            selected = [rng.choice(projects).id]
        approval_edges += len(selected)
        ballots.append(Ballot(
            id=str(uuid4()),
            process_id=process_id,
            voter_key=f"SIM-{uuid4()}",
            approvals=[Approval(project_id=project_id) for project_id in selected],
        ))

    db.add_all(ballots)
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise
    total = db.scalar(select(func.count(Ballot.id)).where(Ballot.process_id == process_id)) or 0
    return {
        "status": "simulation_completed",
        "simulated_ballots_added": count,
        "approval_edges_added": approval_edges,
        "total_ballots_now": total,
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
            "approvals": approvals,
            "real_approvals": real_approvals,
            "approval_share_percent": round(100 * approvals / total_ballots, 2) if total_ballots else 0,
            "real_approval_share_percent": round(100 * real_approvals / real_ballots, 2) if real_ballots else 0,
        })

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
        "allocation_status": "not_run",
        "allocation_notice": "This dashboard reports approval data only. No project funding decision has been calculated.",
        "projects": project_rows,
    }


@router.post("/{process_id}/close", response_model=ProcessRead)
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
