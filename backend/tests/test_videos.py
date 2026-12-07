import io
from unittest.mock import patch

_MOCK_METADATA = {
    "duration": 10.0,
    "width": 1920,
    "height": 1080,
    "fps": 30.0,
    "codec": "h264",
    "has_audio": True,
    "container_format": "mov,mp4,m4a,3gp,3g2,mj2",
    "size_bytes": 1024,
}


def _create_session(client):
    return client.post("/api/sessions/", json={"title": "Video Test"}).json()


def _upload_video(client, session_id, filename="test.mp4"):
    file_content = b"fake video content"
    files = {"file": (filename, io.BytesIO(file_content), "video/mp4")}
    with (
        patch("app.services.ffmpeg_service.extract_metadata", return_value=_MOCK_METADATA),
        patch("app.services.ffmpeg_service.generate_thumbnails", return_value=[]),
        patch("app.services.ffmpeg_service.generate_preview_strip", return_value=""),
    ):
        resp = client.post(f"/api/sessions/{session_id}/videos", files=files)
    return resp


def test_upload_video(client):
    session = _create_session(client)
    resp = _upload_video(client, session["id"])
    assert resp.status_code == 202, resp.text
    data = resp.json()
    assert data["session_id"] == session["id"]
    assert data["original_filename"] == "test.mp4"


def test_get_video(client):
    session = _create_session(client)
    upload_resp = _upload_video(client, session["id"])
    assert upload_resp.status_code == 202
    video_id = upload_resp.json()["id"]

    resp = client.get(f"/api/videos/{video_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == video_id
    assert data["session_id"] == session["id"]


def test_delete_video(client):
    session = _create_session(client)
    upload_resp = _upload_video(client, session["id"])
    assert upload_resp.status_code == 202
    video_id = upload_resp.json()["id"]

    del_resp = client.delete(f"/api/videos/{video_id}")
    assert del_resp.status_code == 204

    get_resp = client.get(f"/api/videos/{video_id}")
    assert get_resp.status_code == 404


def test_upload_invalid_extension(client):
    session = _create_session(client)
    file_content = b"not a video"
    files = {"file": ("document.txt", io.BytesIO(file_content), "text/plain")}
    resp = client.post(f"/api/sessions/{session['id']}/videos", files=files)
    assert resp.status_code in (400, 422)
