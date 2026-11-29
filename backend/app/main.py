from fastapi import FastAPI

app = FastAPI(
    title="SYNAPSE API",
    description="An AI Multi-Agent System That Shows Its Work",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to SYNAPSE",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "project": "SYNAPSE"
    }