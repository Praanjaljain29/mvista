"""
Tests for memory entity CRUD endpoints.
Covers frames, observations, clips, events, entities (create, list, delete).
"""


def _setup(client):
    """Create a session and a minimal video record, return video_id."""
    from app.models.session import Session
    from app.models.video import Video

    # Use API for session
    session = client.post("/api/sessions/", json={"title": "Memory Test"}).json()
    return session


def _make_video(db_session, session_id):
    from app.models.video import Video

    v = Video(
        session_id=session_id,
        original_filename="mem_test.mp4",
        storage_path="/tmp/mem_test.mp4",
        size_bytes=512,
        upload_status="ready",
    )
    db_session.add(v)
    db_session.commit()
    db_session.refresh(v)
    return v


# ── Frames ────────────────────────────────────────────────────────────────────


def test_create_and_list_frames(client, db_session):
    session = _setup(client)
    video = _make_video(db_session, session["id"])

    resp = client.post(
        "/api/memory/frames",
        json={"video_id": video.id, "timestamp": 1.5},
    )
    assert resp.status_code == 201
    frame_id = resp.json()["id"]

    list_resp = client.get(f"/api/memory/frames?video_id={video.id}")
    assert list_resp.status_code == 200
    ids = [f["id"] for f in list_resp.json()]
    assert frame_id in ids


def test_delete_frame(client, db_session):
    session = _setup(client)
    video = _make_video(db_session, session["id"])

    frame_id = client.post(
        "/api/memory/frames", json={"video_id": video.id, "timestamp": 2.0}
    ).json()["id"]

    del_resp = client.delete(f"/api/memory/frames/{frame_id}")
    assert del_resp.status_code == 204

    get_resp = client.get(f"/api/memory/frames/{frame_id}")
    assert get_resp.status_code == 404


# ── Observations ──────────────────────────────────────────────────────────────


def test_create_and_list_observations(client, db_session):
    session = _setup(client)
    video = _make_video(db_session, session["id"])

    resp = client.post(
        "/api/memory/observations",
        json={"video_id": video.id, "description": "A person walks in"},
    )
    assert resp.status_code == 201
    obs_id = resp.json()["id"]

    list_resp = client.get(f"/api/memory/observations?video_id={video.id}")
    assert list_resp.status_code == 200
    assert any(o["id"] == obs_id for o in list_resp.json())


def test_delete_observation(client, db_session):
    session = _setup(client)
    video = _make_video(db_session, session["id"])

    obs_id = client.post(
        "/api/memory/observations",
        json={"video_id": video.id, "description": "To delete"},
    ).json()["id"]

    del_resp = client.delete(f"/api/memory/observations/{obs_id}")
    assert del_resp.status_code == 204

    get_resp = client.get(f"/api/memory/observations/{obs_id}")
    assert get_resp.status_code == 404


# ── Clips ─────────────────────────────────────────────────────────────────────


def test_create_and_list_clips(client, db_session):
    session = _setup(client)
    video = _make_video(db_session, session["id"])

    resp = client.post(
        "/api/memory/clips",
        json={"video_id": video.id, "start_time": 0.0, "end_time": 5.0},
    )
    assert resp.status_code == 201
    clip_id = resp.json()["id"]

    list_resp = client.get(f"/api/memory/clips?video_id={video.id}")
    assert list_resp.status_code == 200
    assert any(c["id"] == clip_id for c in list_resp.json())


def test_delete_clip(client, db_session):
    session = _setup(client)
    video = _make_video(db_session, session["id"])

    clip_id = client.post(
        "/api/memory/clips",
        json={"video_id": video.id, "start_time": 1.0, "end_time": 3.0},
    ).json()["id"]

    del_resp = client.delete(f"/api/memory/clips/{clip_id}")
    assert del_resp.status_code == 204

    get_resp = client.get(f"/api/memory/clips/{clip_id}")
    assert get_resp.status_code == 404


# ── Events ────────────────────────────────────────────────────────────────────


def test_create_and_list_events(client, db_session):
    session = _setup(client)
    video = _make_video(db_session, session["id"])

    resp = client.post(
        "/api/memory/events",
        json={"video_id": video.id, "start_time": 0.0, "end_time": 2.0},
    )
    assert resp.status_code == 201
    event_id = resp.json()["id"]

    list_resp = client.get(f"/api/memory/events?video_id={video.id}")
    assert list_resp.status_code == 200
    assert any(e["id"] == event_id for e in list_resp.json())


def test_delete_event(client, db_session):
    session = _setup(client)
    video = _make_video(db_session, session["id"])

    event_id = client.post(
        "/api/memory/events",
        json={"video_id": video.id, "start_time": 0.5, "end_time": 1.5},
    ).json()["id"]

    del_resp = client.delete(f"/api/memory/events/{event_id}")
    assert del_resp.status_code == 204

    get_resp = client.get(f"/api/memory/events/{event_id}")
    assert get_resp.status_code == 404


# ── Entities ──────────────────────────────────────────────────────────────────


def test_create_and_list_entities(client, db_session):
    session = _setup(client)
    video = _make_video(db_session, session["id"])

    resp = client.post(
        "/api/memory/entities",
        json={
            "video_id": video.id,
            "entity_type": "person",
            "display_name": "Subject A",
        },
    )
    assert resp.status_code == 201
    entity_id = resp.json()["id"]

    list_resp = client.get(f"/api/memory/entities?video_id={video.id}")
    assert list_resp.status_code == 200
    assert any(e["id"] == entity_id for e in list_resp.json())


def test_delete_entity(client, db_session):
    session = _setup(client)
    video = _make_video(db_session, session["id"])

    entity_id = client.post(
        "/api/memory/entities",
        json={
            "video_id": video.id,
            "entity_type": "object",
            "display_name": "Chair",
        },
    ).json()["id"]

    del_resp = client.delete(f"/api/memory/entities/{entity_id}")
    assert del_resp.status_code == 204

    get_resp = client.get(f"/api/memory/entities/{entity_id}")
    assert get_resp.status_code == 404
