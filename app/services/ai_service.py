
import time

from google import genai

from app.config import Config
from app.services.retrieval_service import search_documents
from app.services.rag_service import search_faq


# ==================================
# 1. GEMINI CONFIGURATION
# ==================================

GEMINI_MODEL = "gemini-3.5-flash-lite"

MAX_RETRIES = 3

RETRY_DELAYS = [2, 4]

RETRYABLE_ERRORS = [429, 500, 502, 503, 504]

client = None


def get_gemini_client():

    global client

    if client is None:

        if not Config.GEMINI_API_KEY:
            raise ValueError(
                "Gemini API key is not configured."
            )

        client = genai.Client(
            api_key=Config.GEMINI_API_KEY
        )

    return client


# ==================================
# 2. GENERATE AI RESPONSE
# ==================================

def generate_ai_answer(question, retrieved_chunks):

    # Prepare context from retrieved document chunks
    context = "\n\n".join(
        chunk["text"] for chunk in retrieved_chunks
    )

    prompt = f"""
You are Smart Campus AI, an intelligent assistant
for CMP Degree College.

Your task is to answer the student's question using
ONLY the information provided in the context below.

LANGUAGE RULES (VERY IMPORTANT):

1. First identify the language and writing style
   used in the student's question.

2. If the student asks in Hindi using Devanagari script,
   respond in natural Hindi using Devanagari script.

3. If the student asks in Hinglish (Hindi written using
   English/Roman letters), respond in natural Hinglish
   using English/Roman letters.

4. If the student asks in English, respond in English.

5. If the student mixes Hindi and English, naturally
   follow the same mixed-language style.

6. Do not automatically respond in English.

7. Keep technical terms, course names, subject names
   and official terminology in their commonly used form.

8. Maintain the same language throughout the answer.
   Do not unnecessarily switch languages.

STRICT INFORMATION RULES:

1. Use only the provided context to answer.
2. Do not invent or assume college or university information.
3. If the context does not contain the required information,
   clearly say that the information is not available in
   the provided documents.
4. Give a clear, natural and relevant answer.
5. Keep the answer concise but include important details.
6. Do not mention document names, chunk IDs or internal
   retrieval details.
7. Do not repeat the entire context.
8. If the question is unrelated to college information,
   politely explain that you are designed to assist with
   college-related queries.
9. Preserve factual accuracy even when translating
   information into another language.

CONTEXT:

{context}

STUDENT QUESTION:

{question}

FINAL ANSWER:
"""

    gemini = get_gemini_client()

    response = None

    # Automatic retry mechanism
    for attempt in range(MAX_RETRIES):

        try:

            response = gemini.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )

            break

        except Exception as error:

            # Get API error status code
            status_code = (
                getattr(error, "code", None)
                or getattr(error, "status_code", None)
            )

            # Retry only temporary API errors
            if status_code not in RETRYABLE_ERRORS:
                raise

            # Stop after maximum attempts
            if attempt == MAX_RETRIES - 1:
                raise

            wait_time = RETRY_DELAYS[attempt]

            print(
                f"Gemini API temporary error: {status_code}. "
                f"Retrying in {wait_time} seconds..."
            )

            time.sleep(wait_time)

    answer = (response.text or "").strip()

    if not answer:

        return (
            "Sorry, I could not generate an answer. "
            "Please try asking your question again."
        )

    return answer


# ==================================
# 3. MAIN CHATBOT RESPONSE
# ==================================

def generate_reply(message):

    if not message or not message.strip():

        return "Please enter a valid question."

    try:

        # First priority: Document-based RAG
        retrieved_chunks = search_documents(
            message,
            top_k=3
        )

        if retrieved_chunks:

            return generate_ai_answer(
                message,
                retrieved_chunks
            )

        # Secondary fallback: MySQL FAQ
        faq_result = search_faq(message)

        if faq_result["status"] in ["success", "ambiguous"]:

            return faq_result["answer"]

        return (
            "Sorry, I could not find relevant information "
            "in the available college documents."
        )

    except Exception as error:

        print("AI Service Error:", error)

        return (
            "Sorry, I am unable to process your question "
            "right now. Please try again later."
        )
