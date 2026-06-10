from fastapi import APIRouter
from pydantic import BaseModel
from app.services.embedder import get_embedding
from app.services.vector_store import search_embeddings

router = APIRouter()


class SearchRequest(BaseModel):
    query: str
    top_k: int = 5


@router.post("/search")
def search(request: SearchRequest):
   
    print(f"Embedding query: {request.query}")
    query_vector = get_embedding(request.query)

    print("Searching Qdrant...")
    results = search_embeddings(query_vector, top_k=request.top_k)

    formatted = []
    for r in results:
        formatted.append({
            "score": r.score,
            "text": r.payload.get("text"),
            "file_name": r.payload.get("file_name"),
            "chunk_index": r.payload.get("chunk_index"),
            "chunking_method": r.payload.get("chunking_method"),
            "embedding_model": r.payload.get("embedding_model")
        })

    return {
        "query": request.query,
        "results": formatted
    }