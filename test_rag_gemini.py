
from app.services.retrieval_service import search_documents
from app.services.ai_service import generate_ai_answer


# Test question
question = input("Enter your question: ")


print("\nSearching university documents...")

# Retrieve relevant document chunks
chunks = search_documents(
    question,
    top_k=3
)

print("Retrieved chunks:", len(chunks))


if not chunks:

    print("\nNo relevant document information found.")

else:

    print("\nRetrieved Chunk Details:")

    for index, chunk in enumerate(chunks, start=1):

        print(f"\nChunk {index}")
        print("Document:", chunk["document"])
        print("Distance:", round(chunk["distance"], 4))
        print("Content Preview:", chunk["text"][:300])

    print("\nGenerating answer using Gemini...")

    answer = generate_ai_answer(
        question,
        chunks
    )

    print("\n" + "=" * 50)
    print("SMART CAMPUS AI RESPONSE")
    print("=" * 50)

    print(answer)

    print("\n" + "=" * 50)
    print("RAG + GEMINI TEST COMPLETED")
