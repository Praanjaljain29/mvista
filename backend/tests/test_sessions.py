def test_create_session(client):
    resp = client.post("/api/sessions/", json={"title": "Test Session"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Test Session"
    assert "id" in data


def test_list_sessions(client):
    client.post("/api/sessions/", json={"title": "Session A"})
    client.post("/api/sessions/", json={"title": "Session B"})
    resp = client.get("/api/sessions/")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 2


def test_get_session(client):
    created = client.post("/api/sessions/", json={"title": "Get Me"}).json()
    resp = client.get(f"/api/sessions/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["title"] == "Get Me"


def test_update_session(client):
    created = client.post("/api/sessions/", json={"title": "Old Title"}).json()
    resp = client.patch(
        f"/api/sessions/{created['id']}", json={"title": "New Title"}
    )
    assert resp.status_code == 200
    assert resp.json()["title"] == "New Title"


def test_delete_session(client):
    created = client.post("/api/sessions/", json={"title": "Delete Me"}).json()
    del_resp = client.delete(f"/api/sessions/{created['id']}")
    assert del_resp.status_code == 204
    get_resp = client.get(f"/api/sessions/{created['id']}")
    assert get_resp.status_code == 404
