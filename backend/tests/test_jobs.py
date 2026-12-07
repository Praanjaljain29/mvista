from app.services import job_service


def _create_session_and_video(client, db_session):
    """Helper: create a session and a video record for job tests."""
    from app.models.session import Session
    from app.models.video import Video

    session = Session(title="Job Test Session")
    db_session.add(session)
    db_session.commit()
    db_session.refresh(session)

    video = Video(
        session_id=session.id,
        original_filename="test.mp4",
        storage_path="/tmp/test.mp4",
        size_bytes=1024,
        upload_status="pending",
    )
    db_session.add(video)
    db_session.commit()
    db_session.refresh(video)
    return video


def test_create_job(client, db_session):
    video = _create_session_and_video(client, db_session)
    job = job_service.create_job(db_session, video.id, "metadata_extraction")
    assert job.status == "queued"
    assert job.progress == 0.0
    assert job.video_id == video.id


def test_start_job(client, db_session):
    video = _create_session_and_video(client, db_session)
    job = job_service.create_job(db_session, video.id, "metadata_extraction")
    started = job_service.start_job(db_session, job.id)
    assert started.status == "running"
    assert started.started_at is not None


def test_complete_job(client, db_session):
    video = _create_session_and_video(client, db_session)
    job = job_service.create_job(db_session, video.id, "thumbnail_generation")
    job_service.start_job(db_session, job.id)
    completed = job_service.complete_job(db_session, job.id)
    assert completed.status == "completed"
    assert completed.progress == 100.0


def test_fail_job(client, db_session):
    video = _create_session_and_video(client, db_session)
    job = job_service.create_job(db_session, video.id, "preview_generation")
    job_service.start_job(db_session, job.id)
    failed = job_service.fail_job(db_session, job.id, "ffmpeg not found")
    assert failed.status == "failed"
    assert failed.error_message == "ffmpeg not found"


def test_get_jobs_for_video(client, db_session):
    video = _create_session_and_video(client, db_session)
    job_service.create_job(db_session, video.id, "metadata_extraction")
    job_service.create_job(db_session, video.id, "thumbnail_generation")
    jobs = job_service.get_jobs_for_video(db_session, video.id)
    assert len(jobs) >= 2
    assert all(j.video_id == video.id for j in jobs)
