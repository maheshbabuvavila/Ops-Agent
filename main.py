from fastapi import FastAPI

app = FastAPI(title="Ops Agent")

@app.get("/")
def home():
    return {"message": "Ops Agent is running"}