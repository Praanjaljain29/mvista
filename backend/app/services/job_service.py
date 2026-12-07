from datetime import datetime

from sqlalchemy.orm import Session

from app.models.processing_job import ProcessingJob


def create_job(db: Session, video_id: int, job_type: str) -> ProcessingJob:
    job = ProcessingJob(video_id=video_id, job_type=job_type, status="queued", progress=0.0)
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


def start_job(db: Session, job_id: int) -> ProcessingJob:
    job = db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
    if job is None:
        raise ValueError(f"Job {job_id} not found")
    job.status = "running"
    job.started_at = datetime.utcnow()
    db.commit()
    db.refresh(job)
    return job


def complete_job(db: Session, job_id: int, progress: float = 100.0) -> ProcessingJob:
    job = db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
    if job is None:
        raise ValueError(f"Job {job_id} not found")
    job.status = "completed"
    job.progress = progress
    job.completed_at = datetime.utcnow()
    db.commit()
    db.refresh(job)
    return job


def fail_job(db: Session, job_id: int, error_message: str) -> ProcessingJob:
    job = db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
    if job is None:
        raise ValueError(f"Job {job_id} not found")
    job.status = "failed"
    job.error_message = error_message
    job.completed_at = datetime.utcnow()
    db.commit()
    db.refresh(job)
    return job


def cancel_job(db: Session, job_id: int) -> ProcessingJob:
    job = db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()
    if job is None:
        raise ValueError(f"Job {job_id} not found")
    job.status = "cancelled"
    job.completed_at = datetime.utcnow()
    db.commit()
    db.refresh(job)
    return job


def get_job(db: Session, job_id: int) -> ProcessingJob | None:
    return db.query(ProcessingJob).filter(ProcessingJob.id == job_id).first()


def get_jobs_for_video(db: Session, video_id: int) -> list[ProcessingJob]:
    return db.query(ProcessingJob).filter(ProcessingJob.video_id == video_id).all()
