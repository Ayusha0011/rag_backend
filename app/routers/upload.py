from fastapi import APIRouter, UploadFile, File, Query
from app.services.extractor import extract_text
from app.services.chunker import chunk_text
from app.services.embedder import get_embeddings_batch
from app.services.vector_store import create_collection_if_not_exists, store_embeddings
from app.services.metadata_store import save_metadata
import tempfile
import os

router = APIRouter()


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    chunking_method: str = Query(default="semantic", enum=["semantic", "recursive"])
):
    suffix = os.path.splitext(file.filename)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        contents = await file.read()
        tmp.write(contents)
        tmp_path = tmp.name

    try:
    
        print(f"Extracting text from {file.filename}...")
        text = extract_text(tmp_path, file.filename)

        if not text:
            return {"error": "Could not extract text from file"}


        print(f"Chunking with method: {chunking_method}...")
        chunks = chunk_text(text, method=chunking_method)

        if not chunks:
            return {"error": "No chunks produced"}

   
        print(f"Embedding {len(chunks)} chunks...")
        embeddings = get_embeddings_batch(chunks)


        print("Storing in Qdrant...")
        create_collection_if_not_exists()
        metadata = {
            "file_name": file.filename,
            "chunking_method": chunking_method,
            "embedding_model": "gemini-embedding-001"
        }
        store_embeddings(chunks, embeddings, metadata)


        print("Saving metadata to PostgreSQL...")
        save_metadata(
            file_name=file.filename,
            chunking_method=chunking_method,
            embedding_model="gemini-embedding-001",
            chunk_count=len(chunks)
        )

    finally:
        os.unlink(tmp_path)

    return {
        "message": "File uploaded successfully",
        "file_name": file.filename,
        "chunking_method": chunking_method,
        "embedding_model": "gemini-embedding-001",
        "chunk_count": len(chunks)
    }