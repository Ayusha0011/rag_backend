from fastapi import FastAPI
from app.routers import upload, search, agent
from app.services.metadata_store import init_db

app = FastAPI(title="RAG Backend")

init_db()

app.include_router(upload.router)
app.include_router(search.router)
app.include_router(agent.router)


@app.get("/")
def root():
    return {"message": "RAG Backend is running"}