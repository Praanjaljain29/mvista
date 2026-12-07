_EXPECTED_AI_REPLY = (
    "AI conversational intelligence is not yet configured for this platform. "
    "Your message has been saved."
)


def _create_session(client):
    return client.post("/api/sessions/", json={"title": "Chat Session"}).json()


def _create_conversation(client, session_id):
    return client.post(
        f"/api/sessions/{session_id}/conversations", json={"title": "Test Conv"}
    ).json()


def test_create_conversation(client):
    session = _create_session(client)
    resp = client.post(
        f"/api/sessions/{session['id']}/conversations", json={"title": "My Conv"}
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["session_id"] == session["id"]


def test_send_message(client):
    session = _create_session(client)
    conv = _create_conversation(client, session["id"])

    resp = client.post(
        f"/api/conversations/{conv['id']}/messages",
        json={"role": "user", "content": "What happens in this video?"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["total"] == 2
    messages = data["items"]
    assert messages[0]["role"] == "user"
    assert messages[1]["role"] == "assistant"
    assert messages[1]["content"] == _EXPECTED_AI_REPLY


def test_get_messages(client):
    session = _create_session(client)
    conv = _create_conversation(client, session["id"])

    client.post(
        f"/api/conversations/{conv['id']}/messages",
        json={"role": "user", "content": "Hello"},
    )

    resp = client.get(f"/api/conversations/{conv['id']}/messages")
    assert resp.status_code == 200
    data = resp.json()
    # 1 user msg + 1 assistant auto-reply
    assert data["total"] >= 2
    roles = [m["role"] for m in data["items"]]
    assert "user" in roles
    assert "assistant" in roles
