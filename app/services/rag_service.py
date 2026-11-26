
import re

from app.models.university_faq import UniversityFAQ


STOPWORDS = {
    "how", "can", "i", "you", "the", "is", "are",
    "a", "an", "of", "for", "to", "in", "on",
    "what", "where", "when", "which", "do",
    "does", "tell", "me", "about", "please",
    "my", "your", "and", "or", "with"
}


def normalize_text(text):

    text = text.lower()

    text = re.sub(r"[^a-z0-9\s]", " ", text)

    text = re.sub(r"\s+", " ", text).strip()

    return text


def process_words(text):

    words = normalize_text(text).split()

    processed_words = set()

    for word in words:

        if word in STOPWORDS:
            continue

        if word.endswith("ies") and len(word) > 4:
            word = word[:-3] + "y"

        elif word.endswith("s") and not word.endswith("ss") and len(word) > 3:
            word = word[:-1]

        processed_words.add(word)

    return processed_words


def search_faq(user_question):

    user_words = process_words(user_question)

    if not user_words:
        return {
            "status": "not_found",
            "answer": "Please ask a meaningful university-related question."
        }

    faqs = UniversityFAQ.query.filter_by(
        is_active=True
    ).all()

    scored_faqs = []

    for faq in faqs:

        question_words = process_words(faq.question)

        keyword_words = process_words(faq.keywords or "")

        keyword_matches = user_words.intersection(keyword_words)

        question_matches = user_words.intersection(question_words)

        score = (len(keyword_matches) * 2) + len(question_matches)

        if score > 0:
            scored_faqs.append((score, faq))

    if not scored_faqs:
        return {
            "status": "not_found",
            "answer": "Sorry, I could not find relevant university information."
        }

    # Sort FAQs by highest matching score
    scored_faqs.sort(key=lambda item: item[0], reverse=True)

    best_score = scored_faqs[0][0]

    if best_score < 2:
        return {
            "status": "not_found",
            "answer": "Sorry, I could not find relevant university information."
        }

    # Find all FAQs having the highest score
    top_matches = [
        faq for score, faq in scored_faqs
        if score == best_score
    ]

    # Collect unique matching categories
    categories = list(dict.fromkeys(
        faq.category for faq in top_matches
    ))

    # Ask clarification if multiple categories have equal scores
    if len(categories) > 1:

        category_text = " or ".join(categories)

        return {
            "status": "ambiguous",
            "answer": (
                f"Are you asking about {category_text}? "
                "Please clarify so I can provide the correct information."
            ),
            "categories": categories
        }

    # Return the best matching FAQ
    best_match = top_matches[0]

    return {
        "status": "success",
        "category": best_match.category,
        "answer": best_match.answer,
        "matched_question": best_match.question,
        "score": best_score
    }
