from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Ops Agent")

servers = [
    {"id": 1, "name": "web-01", "status": "running", "cpu_cores": 2},
    {"id": 2, "name": "db-01", "status": "stopped", "cpu_cores": 4},
    {"id": 3, "name": "cache-01", "status": "running", "cpu_cores": 8},
]
actions = []
audit_log = []

class ActionRequest(BaseModel):
    server_id: int
    action: Literal["restart", "scale_up"]

def find(items, item_id):
    for item in items:
        if item["id"] == item_id:
            return item
    raise HTTPException(status_code=404, detail="Not found")

@app.get("/servers")
def list_servers():
    return servers

@app.post("/actions")
def suggest_action(request: ActionRequest):
    find(servers, request.server_id)  # the server must exist
    action = {"id": len(actions) + 1, "server_id": request.server_id,
              "action": request.action, "status": "pending"}
    actions.append(action)
    return action

@app.post("/actions/{action_id}/{decision}")
def decide(action_id: int, decision: Literal["approve", "reject"]):
    action = find(actions, action_id)
    if action["status"] != "pending":
        raise HTTPException(status_code=409, detail="Already decided")

    if decision == "approve":
        server = find(servers, action["server_id"])
        if action["action"] == "restart":
            server["status"] = "running"
        else:
            server["cpu_cores"] += 2
        action["status"] = "approved"
    else:
        action["status"] = "rejected"

    audit_log.append(dict(action))
    return action

@app.get("/audit-log")
def get_audit_log():
    return audit_log