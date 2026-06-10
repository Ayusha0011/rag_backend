from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct
from app.config import QDRANT_HOST, QDRANT_PORT
import uuid

client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

COLLECTION_NAME = "documents"
VECTOR_SIZE = 3072 

def create_collection_if_not_exists():
    existing = client.get_collections().collections
    names = [c.name for c in existing]

    if COLLECTION_NAME not in names:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=VECTOR_SIZE,
                distance=Distance.COSINE
            )
        )
        print(f"Collection '{COLLECTION_NAME}' created.")
    else:
        print(f"Collection '{COLLECTION_NAME}' already exists.")


def store_embeddings(chunks: list[str], embeddings: list[list[float]], metadata: dict):
    points = []
    for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        point = PointStruct(
            id=str(uuid.uuid4()),
            vector=embedding,
            payload={
                "text": chunk,
                "file_name": metadata.get("file_name"),
                "chunk_index": i,
                "chunking_method": metadata.get("chunking_method"),
                "embedding_model": metadata.get("embedding_model"),
            }
        )
        points.append(point)

    client.upsert(collection_name=COLLECTION_NAME, points=points)
    print(f"Stored {len(points)} chunks in Qdrant.")


def search_embeddings(query_vector: list[float], top_k: int = 5):
    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=top_k
    ).points
    return results
def create_dot_collection():
    existing = client.get_collections().collections
    names = [c.name for c in existing]

    if "documents_dot" not in names:
        client.create_collection(
            collection_name="documents_dot",
            vectors_config=VectorParams(
                size=VECTOR_SIZE,
                distance=Distance.DOT
            )
        )
        print("Dot product collection created.")


def search_dot(query_vector: list[float], top_k: int = 5):
    results = client.query_points(
        collection_name="documents_dot",
        query=query_vector,
        limit=top_k
    ).points
    return results

def store_embeddings_dot(chunks: list[str], embeddings: list[list[float]], metadata: dict):
    points = []
    for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        point = PointStruct(
            id=str(uuid.uuid4()),
            vector=embedding,
            payload={
                "text": chunk,
                "file_name": metadata.get("file_name"),
                "chunk_index": i,
                "chunking_method": metadata.get("chunking_method"),
                "embedding_model": metadata.get("embedding_model"),
            }
        )
        points.append(point)

    client.upsert(collection_name="documents_dot", points=points)
    print(f"Stored {len(points)} chunks in dot product collection.")

if __name__ == "__main__":
    create_collection_if_not_exists()
    print("Qdrant connection successful.")