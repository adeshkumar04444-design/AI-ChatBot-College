
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


# ==================================
# 1. PROJECT CONFIGURATION
# ==================================

DB_DIR = Path("data/vector_db")

COLLECTION_NAME = "campus_documents"

# Same multilingual model used in embedding_service.py
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# Maximum accepted cosine distance
DISTANCE_THRESHOLD = 0.55


# ==================================
# 2. INITIALIZE MODEL AND DATABASE
# ==================================

print("Loading multilingual embedding model...")

model = SentenceTransformer(MODEL_NAME)

print("Multilingual embedding model loaded successfully!")


client = chromadb.PersistentClient(
    path=str(DB_DIR)
)

collection = client.get_collection(
    name=COLLECTION_NAME
)


# ==================================
# 3. SEARCH DOCUMENTS
# ==================================

def search_documents(question, top_k=3):

    if not question or not question.strip():
        return []

    # Check whether collection contains documents
    total_documents = collection.count()

    if total_documents == 0:
        return []

    # Validate top_k
    top_k = max(1, int(top_k))

    # Convert question into multilingual embedding
    question_embedding = model.encode(
        question,
        normalize_embeddings=True
    ).tolist()

    # Search similar chunks
    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=min(top_k, total_documents)
    )

    retrieved_chunks = []

    if results["documents"] and results["documents"][0]:

        for index, text in enumerate(results["documents"][0]):

            distance = results["distances"][0][index]

            # Accept only relevant chunks
            if distance <= DISTANCE_THRESHOLD:

                retrieved_chunks.append({

                    "text": text,

                    "document": results["metadatas"][0][index]["document"],

                    "distance": distance

                })

    return retrieved_chunks


# ==================================
# 4. TEST RETRIEVAL
# ==================================

if __name__ == "__main__":

    question = input("Enter your question: ")

    results = search_documents(question)

    print("\nRelevant Results:\n")

    for index, result in enumerate(results, start=1):

        print(f"\nResult {index}")

        print("-" * 50)

        print(result["text"])

        print("Distance:", round(result["distance"], 4))

    print("\nTotal relevant chunks:", len(results))
