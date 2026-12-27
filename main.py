from fastapi import FastAPI, HTTPException

app = FastAPI(title="Ops Agent")

# Pretend servers, kept in memory for now
servers = [
    {"id": 1, "name": "web-01", "status": "running", "cpu_cores": 2},
    {"id": 2, "name": "db-01", "status": "stopped", "cpu_cores": 4},
    {"id": 3, "name": "cache-01", "status" : "running", "cpu_cores": 8},
    
]

@app.get("/")
def home():
    return {"message": "Ops Agent is running"}

@app.get("/servers")
def list_servers():
    return servers

@app.get("/servers/{server_id}")
def get_server(server_id: int):
    for server in servers:
        if server["id"] == server_id:
            return server
    raise HTTPException(status_code=404, detail="Server not found")