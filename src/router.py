from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, status

from src import repository
from src.analyzer import analyze
from src.schemas import JobCreate, JobRead, StatusCounts

router = APIRouter(tags=["Text analysis jobs"])


@router.post("/jobs", response_model=JobRead, status_code=status.HTTP_201_CREATED)
def create_job(payload: JobCreate):
    return repository.create_job(payload.text, analyze(payload.text))


@router.get("/jobs", response_model=list[JobRead])
def list_jobs(limit: int = Query(default=20, ge=1, le=100)):
    return repository.list_jobs(limit)


@router.get("/jobs/{job_id}", response_model=JobRead)
def get_job(job_id: UUID):
    job = repository.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return job


@router.put("/jobs/{job_id}", response_model=JobRead)
def update_job(job_id: UUID, payload: JobCreate):
    job = repository.update_job(job_id, payload.text, analyze(payload.text))
    if job is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return job


@router.delete("/jobs/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(job_id: UUID):
    if not repository.delete_job(job_id):
        raise HTTPException(status_code=404, detail="Задача не найдена")


@router.get("/stats", response_model=StatusCounts, tags=["Statistics"])
def stats():
    return repository.get_status_counts()
