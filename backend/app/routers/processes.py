from uuid import uuid4
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Process, Project, Ballot, Approval
from app.schemas.process import ProcessCreate, ProcessRead, ProjectCreate, ProjectRead, BallotCreate

router = APIRouter()

@router.post("", response_model=ProcessRead, status_code=201)
def create_process(payload: ProcessCreate, db: Session = Depends(get_db)):
    item = Process(id=str(uuid4()), title=payload.title, description=payload.description,
                   budget=payload.budget, currency=payload.currency, status="draft")
    db.add(item); db.commit(); db.refresh(item)
    return item

@router.get("", response_model=list[ProcessRead])
def list_processes(db: Session = Depends(get_db)):
    return db.scalars(select(Process).order_by(Process.created_at.desc())).all()

@router.get("/{process_id}", response_model=ProcessRead)
def get_process(process_id: str, db: Session = Depends(get_db)):
    item = db.get(Process, process_id)
    if item is None: raise HTTPException(404, "Process not found")
    return item

@router.post("/{process_id}/projects", response_model=ProjectRead, status_code=201)
def create_project(process_id: str, payload: ProjectCreate, db: Session = Depends(get_db)):
    process = db.get(Process, process_id)
    if process is None: raise HTTPException(404, "Process not found")
    if process.status != "draft": raise HTTPException(409, "Projects can only be added while draft")
    project = Project(id=str(uuid4()), process_id=process_id, title=payload.title,
                      description=payload.description, cost=payload.cost, position=len(process.projects))
    db.add(project); db.commit(); db.refresh(project)
    return project

@router.get("/{process_id}/projects", response_model=list[ProjectRead])
def list_projects(process_id: str, db: Session = Depends(get_db)):
    if db.get(Process, process_id) is None: raise HTTPException(404, "Process not found")
    return db.scalars(select(Project).where(Project.process_id == process_id).order_by(Project.position)).all()

@router.post("/{process_id}/open", response_model=ProcessRead)
def open_process(process_id: str, db: Session = Depends(get_db)):
    process = db.get(Process, process_id)
    if process is None: raise HTTPException(404, "Process not found")
    if process.status != "draft": raise HTTPException(409, "Only draft processes can be opened")
    if not process.projects: raise HTTPException(409, "Add at least one project before opening")
    process.status = "open"; db.commit(); db.refresh(process)
    return process

@router.post("/{process_id}/ballots", status_code=201)
def submit_ballot(process_id: str, payload: BallotCreate, db: Session = Depends(get_db)):
    process = db.get(Process, process_id)
    if process is None: raise HTTPException(404, "Process not found")
    if process.status != "open": raise HTTPException(409, "Ballots accepted only while open")
    if len(set(payload.approved_project_ids)) != len(payload.approved_project_ids):
        raise HTTPException(422, "Duplicate project IDs in ballot")
    valid_ids = set(db.scalars(select(Project.id).where(
        Project.process_id == process_id, Project.id.in_(payload.approved_project_ids))).all())
    if valid_ids != set(payload.approved_project_ids):
        raise HTTPException(422, "Ballot contains unknown project IDs")
    ballot = Ballot(id=str(uuid4()), process_id=process_id, voter_key=payload.voter_key)
    ballot.approvals = [Approval(project_id=pid) for pid in payload.approved_project_ids]
    db.add(ballot)
    try: db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "A ballot already exists for this voter in this process")
    return {"status": "accepted", "ballot_id": ballot.id}

@router.post("/{process_id}/close", response_model=ProcessRead)
def close_process(process_id: str, db: Session = Depends(get_db)):
    process = db.get(Process, process_id)
    if process is None: raise HTTPException(404, "Process not found")
    if process.status != "open": raise HTTPException(409, "Only open processes can be closed")
    process.status = "closed"; db.commit(); db.refresh(process)
    return process
