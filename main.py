import os
from typing import Literal

import psycopg
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from psycopg.rows import dict_row
from pydantic import BaseModel

load_dotenv()
app = FastAPI(title="Ops Agent")

class ActionRequest(BaseModel):
    server_id: int
    action: Literal["restart", "scale_up"]

def connect():
    return psycopg.connect(
        host="localhost", dbname="ops_agent", user="postgres",
        password=os.getenv("DB_PASSWORD"), row_factory=dict_row,
    )

@app.get("/")
def home():
    return {"message": "Ops Agent is running"}

@app.get("/servers")
def list_servers():
    with connect() as db:
        return db.execute("SELECT * FROM servers ORDER BY id").fetchall()

@app.post("/actions")
def suggest_action(request: ActionRequest):
    with connect() as db:
        server = db.execute("SELECT id FROM servers WHERE id = %s",
                            (request.server_id,)).fetchone()
        if server is None:
            raise HTTPException(status_code=404, detail="Server not found")
        return db.execute(
            "INSERT INTO actions (server_id, action) VALUES (%s, %s) RETURNING *",
            (request.server_id, request.action),
        ).fetchone()

@app.post("/actions/{action_id}/{decision}")
def decide(action_id: int, decision: Literal["approve", "reject"]):
    status = "approved" if decision == "approve" else "rejected"
    with connect() as db:
        # Only a pending action can be changed
        action = db.execute(
            "UPDATE actions SET status = %s "
            "WHERE id = %s AND status = 'pending' RETURNING *",
            (status, action_id),
        ).fetchone()
        if action is None:
            raise HTTPException(status_code=409, detail="Not found or already decided")

        if status == "approved":
            if action["action"] == "restart":
                sql = "UPDATE servers SET status = 'running' WHERE id = %s"
            else:
                sql = "UPDATE servers SET cpu_cores = cpu_cores + 2 WHERE id = %s"
            db.execute(sql, (action["server_id"],))

        db.execute("INSERT INTO audit_log (action_id, decision) VALUES (%s, %s)",
                   (action_id, status))
        return action

@app.get("/audit-log")
def get_audit_log():
    with connect() as db:
        return db.execute("SELECT * FROM audit_log ORDER BY id").fetchall()

from google import genai
from google.genai import types

propose_action = {
    "name": "propose_action",
    "description": "Propose one action on one server for a human to approve",
    "parameters": {
        "type": "object",
        "properties": {
            "server_id": {"type": "integer"},
            "action": {"type": "string", "enum": ["restart", "scale_up"]},
        },
        "required": ["server_id", "action"],
    },
}

class Problem(BaseModel):
    description: str

@app.post("/agent/suggest")
def agent_suggest(problem: Problem):
    client = genai.Client()
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f"Servers: {list_servers()}\nProblem: {problem.description}",
        config=types.GenerateContentConfig(
            tools=[types.Tool(function_declarations=[propose_action])],
            tool_config=types.ToolConfig(
                function_calling_config=types.FunctionCallingConfig(mode="ANY")
            ),
        ),
    )
    request = ActionRequest(**response.function_calls[0].args)
    return suggest_action(request)

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:4200"],
                   allow_methods=["*"], allow_headers=["*"])

@app.get("/actions")
def list_actions():
    with connect() as db:
        return db.execute("SELECT * FROM actions ORDER BY id DESC").fetchall()