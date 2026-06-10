# RAG Backend
# RAG Backend
> A production-grade RAG backend system with two RESTful APIs built with FastAPI, Qdrant, PostgreSQL, and Redis.


## Stack
- FastAPI
- Qdrant (vector database)
- PostgreSQL (metadata storage)
- Redis (memory layer)
- Google Gemini (embeddings)
- Groq (LLM)
- LangGraph (agent)

## APIs
- POST /upload — upload PDF or TXT, chunk, embed, store
- POST /search — semantic search over uploaded documents
- POST /chat — RAG agent with memory and interview booking

## Setup

### Using Docker (recommended)
1. Clone the repo
2. Create a .env file (see .env.example)
3. Run:
```cmd
docker-compose up --build
```
4. Visit http://localhost:8000/docs

### Manual setup
```cmd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Environment Variables
See .env.example for required variables.