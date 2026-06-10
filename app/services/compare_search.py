import time
from app.services.embedder import get_embedding
from app.services.vector_store import (
    search_embeddings,
    search_dot,
    create_dot_collection,
    store_embeddings_dot
)
from app.services.vector_store import client, COLLECTION_NAME


def copy_to_dot_collection():
    create_dot_collection()
    points = client.scroll(
        collection_name=COLLECTION_NAME,
        limit=100,
        with_vectors=True
    )[0]
    from qdrant_client.models import PointStruct
    dot_points = []
    for p in points:
        dot_points.append(PointStruct(
            id=str(p.id),
            vector=p.vector,
            payload=p.payload
        ))
    client.upsert(collection_name="documents_dot", points=dot_points)
    print(f"Copied {len(dot_points)} points to dot collection.")

def compare(query: str):
    print(f"\nQuery: {query}")
    print("-" * 50)

    vector = get_embedding(query)

    # cosine search
    start = time.time()
    cosine_results = search_embeddings(vector, top_k=3)
    cosine_time = time.time() - start

    # dot product search
    start = time.time()
    dot_results = search_dot(vector, top_k=3)
    dot_time = time.time() - start

    print(f"COSINE ({cosine_time:.4f}s):")
    for r in cosine_results:
        print(f"  score: {r.score:.4f} | {r.payload.get('text', '')[:80]}")

    print(f"\nDOT PRODUCT ({dot_time:.4f}s):")
    for r in dot_results:
        print(f"  score: {r.score:.4f} | {r.payload.get('text', '')[:80]}")


if __name__ == "__main__":
    copy_to_dot_collection()

    queries = [
        "What is PostgreSQL?",
        "Who created PostgreSQL?",
        "What are the benefits of PostgreSQL?"
    ]

    for query in queries:
        compare(query)