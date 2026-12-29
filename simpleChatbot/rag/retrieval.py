import hashlib
import chromadb

from config import DOCUMENTS_DIR, CHROMA_DIR, COLLECTION_NAME, TOP_K
from rag.document_loader import load_all_documents
from rag.chunking import create_chunks
from rag.embeddings import create_embeddings, create_query_embedding

CHROMA_DIR.mkdir(parents=True, exist_ok=True)
DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)

client = chromadb.PersistentClient(path=str(CHROMA_DIR))
collection = client.get_or_create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"},
)


def index_all_documents():
    documents = load_all_documents(DOCUMENTS_DIR)
    if not documents:
        return 0

    chunks = create_chunks(documents)
    if not chunks:
        return 0

    # Rebuild the index so deleted files do not remain in it.
    existing = collection.get()["ids"]

    texts = [chunk["text"] for chunk in chunks]
    vectors = create_embeddings(texts)
    ids = [
        hashlib.sha256(
            f"{chunk['source']}::{chunk['chunk_id']}".encode("utf-8")
        ).hexdigest()
        for chunk in chunks
    ]

    if existing:
        collection.delete(ids=existing)
    collection.add(
        ids=ids,
        documents=texts,
        embeddings=vectors,
        metadatas=[
            {"source": c["source"], "chunk_id": c["chunk_id"]}
            for c in chunks
        ],
    )
    return len(chunks)


def search_documents(question):
    count = collection.count()
    if count == 0:
        return []

    query_vector = create_query_embedding(question)
    results = collection.query(
        query_embeddings=[query_vector],
        n_results=min(TOP_K, count),
        include=["documents", "metadatas", "distances"],
    )

    docs_result = results.get("documents")
    metas_result = results.get("metadatas")
    distances_result = results.get("distances")

    if docs_result is None or metas_result is None or distances_result is None:
        return []
    if not docs_result or not metas_result or not distances_result:
        return []

    docs = docs_result[0] or []
    metas = metas_result[0] or []
    distances = distances_result[0] or []

    found = []
    for text, metadata, distance in zip(docs, metas, distances):
        if text is None or metadata is None:
            continue
        found.append({
            "text": text,
            "source": metadata.get("source", "Inconnu"),
            "chunk_id": metadata.get("chunk_id", -1),
            "distance": distance,
        })
    return found


def get_document_count():
    return collection.count()
