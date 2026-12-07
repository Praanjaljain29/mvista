from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session as DBSession

from app.database import get_db
from app.schemas.processing import ProcessingJobListResponse, ProcessingJobResponse
from app.services import job_service

router = APIRouter(tags=["processing"])


@router.get("/api/jobs/{job_id}", response_model=ProcessingJobResponse)
def get_job(job_id: int, db: DBSession = Depends(get_db)):
    job = job_service.get_job(db, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.get("/api/videos/{video_id}/jobs", response_model=ProcessingJobListResponse)
def get_jobs_for_video(video_id: int, db: DBSession = Depends(get_db)):
    jobs = job_service.get_jobs_for_video(db, video_id)
    return ProcessingJobListResponse(items=jobs, total=len(jobs))
