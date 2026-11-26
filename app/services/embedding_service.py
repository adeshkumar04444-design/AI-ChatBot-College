
import json
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


# ==================================
# 1. PROJECT CONFIGURATION
# ==================================

CHUNKS_FILE = Path("data/chunks.json")
DB_DIR = Path("data/vector_db")

COLLECTION_NAME = "campus_documents"

# Multilingual embedding model
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

BATCH_SIZE = 32


# ==================================
# 2. INITIALIZE MODEL AND DATABASE
# ==================================

model = None


def get_model():

    global model

    if model is None:

        print("Loading multilingual embedding model...")

        model = SentenceTransformer(MODEL_NAME)

        print("Multilingual embedding model loaded successfully!")

    return model


def get_client():

    DB_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    return chromadb.PersistentClient(
        path=str(DB_DIR)
    )


def load_chunks():

    if not CHUNKS_FILE.exists():

        raise FileNotFoundError(
            "data/chunks.json not found!"
        )

    with CHUNKS_FILE.open(
        "r",
        encoding="utf-8"
    ) as file:

        chunks = json.load(file)

    if not isinstance(chunks, list):

        raise ValueError(
            "Invalid chunks.json format."
        )

    return chunks


# ==================================
# 3. PREPARE EMBEDDINGS
# ==================================

def prepare_embeddings(chunks):

    if not chunks:
        return []

    embedding_model = get_model()

    prepared_data = []

    for start in range(0, len(chunks), BATCH_SIZE):

        batch = chunks[start:start + BATCH_SIZE]

        texts = [
            item["text"]
            for item in batch
        ]

        embeddings = embedding_model.encode(
            texts,
            normalize_embeddings=True
        ).tolist()

        prepared_data.append({

            "ids": [
                item["chunk_id"]
                for item in batch
            ],

            "documents": texts,

            "embeddings": embeddings,

            "metadatas": [
                {
                    "document": item["document"],
                    "document_id": item["document_id"]
                }
                for item in batch
            ]

        })

    return prepared_data


# ==================================
# 4. STORE EMBEDDINGS IN BATCHES
# ==================================

def store_embeddings(collection, prepared_data):

    for index, batch in enumerate(
        prepared_data,
        start=1
    ):

        collection.upsert(
            ids=batch["ids"],
            documents=batch["documents"],
            embeddings=batch["embeddings"],
            metadatas=batch["metadatas"]
        )

        print(
            f"Embedding batch {index}/{len(prepared_data)} stored."
        )


# ==================================
# 5. INCREMENTAL VECTOR DATABASE UPDATE
# ==================================

def update_vector_database(
    changed_document_ids=None,
    deleted_document_ids=None,
    rebuild=False
):

    changed_document_ids = set(
        changed_document_ids or []
    )

    deleted_document_ids = set(
        deleted_document_ids or []
    )

    affected_document_ids = (
        changed_document_ids |
        deleted_document_ids
    )

    # Load current chunks
    all_chunks = load_chunks()

    # Select chunks belonging to changed documents
    changed_chunks = [
        chunk
        for chunk in all_chunks
        if chunk.get("document_id")
        in changed_document_ids
    ]

    # Prepare embeddings before deleting old records
    prepared_data = prepare_embeddings(
        changed_chunks
    )

    client = get_client()

    # ==================================
    # FULL VECTOR DATABASE REBUILD
    # ==================================

    if rebuild:

        print("\nStarting full vector database rebuild...")

        try:

            client.delete_collection(
                COLLECTION_NAME
            )

        except Exception:

            pass

        collection = client.create_collection(
            name=COLLECTION_NAME,
            metadata={
                "hnsw:space": "cosine"
            }
        )

        store_embeddings(
            collection,
            prepared_data
        )

        print("\nFull vector database rebuild completed!")

        print(
            "Total stored chunks:",
            collection.count()
        )

        return

    # ==================================
    # INCREMENTAL UPDATE
    # ==================================

    if not affected_document_ids:

        print("No documents require vector updates.")
        return

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={
            "hnsw:space": "cosine"
        }
    )

    print("\nUpdating affected documents...")

    # Remove old chunks of changed and deleted documents
    for document_id in affected_document_ids:

        collection.delete(
            where={
                "document_id": document_id
            }
        )

        print(
            f"Removed old vectors: {document_id}"
        )

    # Store new chunks for changed documents
    store_embeddings(
        collection,
        prepared_data
    )

    print("\nIncremental vector update completed!")

    print(
        "Total stored chunks:",
        collection.count()
    )

    print("Database location:", DB_DIR)


# ==================================
# 6. FULL REBUILD ENTRY POINT
# ==================================

def create_vector_database():

    chunks = load_chunks()

    if not chunks:

        print("No chunks available!")
        return

    document_ids = {
        chunk["document_id"]
        for chunk in chunks
    }

    update_vector_database(
        changed_document_ids=document_ids,
        rebuild=True
    )


if __name__ == "__main__":

    create_vector_database()
