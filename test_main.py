from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

def test_list_servers():
    response = client.get("/servers")
    assert response.status_code == 200
    assert len(response.json()) >= 3

def test_unknown_server_is_rejected():
    response = client.post("/actions", json={"server_id": 9999, "action": "restart"})
    assert response.status_code == 404

def test_unknown_action_is_rejected():
    response = client.post("/actions", json={"server_id": 1, "action": "delete"})
    assert response.status_code == 422

def test_action_cannot_be_approved_twice():
    action = client.post("/actions", json={"server_id": 1, "action": "restart"}).json()
    url = f"/actions/{action['id']}/approve"
    assert client.post(url).status_code == 200
    assert client.post(url).status_code == 409