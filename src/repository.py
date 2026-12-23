import json
from datetime import datetime, timezone
from uuid import UUID, uuid4

from src.database import db

INDEX_KEY = "textlab:jobs"


def _key(job_id: UUID | str) -> str:
    return f"textlab:job:{job_id}"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def create_job(text: str, result: dict) -> dict:
    job_id = str(uuid4())
    now = _now()
    job = {
        "id": job_id,
        "text": text,
        "status": "done",
        "result": result,
        "error": None,
        "created_at": now,
        "updated_at": now,
    }
    with db.pipeline() as pipe:
        pipe.set(_key(job_id), json.dumps(job, ensure_ascii=False))
        pipe.lpush(INDEX_KEY, job_id)
        pipe.execute()
    return job


def get_job(job_id: UUID) -> dict | None:
    raw = db.get(_key(job_id))
    return json.loads(raw) if raw is not None else None


def list_jobs(limit: int) -> list[dict]:
    job_ids = db.lrange(INDEX_KEY, 0, limit - 1)
    if not job_ids:
        return []
    return [
        json.loads(value)
        for value in db.mget([_key(job_id) for job_id in job_ids])
        if value is not None
    ]


def update_job(job_id: UUID, text: str, result: dict) -> dict | None:
    job = get_job(job_id)
    if job is None:
        return None
    job.update(text=text, result=result, updated_at=_now())
    if not db.set(_key(job_id), json.dumps(job, ensure_ascii=False), xx=True):
        return None
    return job


def delete_job(job_id: UUID) -> bool:
    with db.pipeline() as pipe:
        pipe.delete(_key(job_id))
        pipe.lrem(INDEX_KEY, 0, str(job_id))
        deleted, _ = pipe.execute()
    return bool(deleted)


def get_status_counts() -> dict[str, int]:
    return {"queued": 0, "processing": 0, "done": db.llen(INDEX_KEY), "failed": 0}
