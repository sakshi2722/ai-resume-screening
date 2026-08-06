# ============================================================
# scorer.py
# Calculates similarity score between resume and job description
# using TF-IDF and Cosine Similarity
# ============================================================

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def calculate_match_score(resume_text: str, jd_text: str) -> float:
    """
    Calculates how similar a resume is to a job description.
    
    Uses TF-IDF to convert text to numbers, then
    uses Cosine Similarity to measure the angle between them.
    
    Returns a score between 0.0 and 100.0 (percentage)
    """

    # TfidfVectorizer converts text into a matrix of numbers
    # It considers how important each word is across documents
    vectorizer = TfidfVectorizer()

    # fit_transform learns the vocabulary and converts both texts
    # We pass both texts as a list so they share the same vocabulary
    tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])

    # cosine_similarity measures how similar the two vectors are
    # Result is a 2x2 matrix — we want position [0][1] (resume vs jd)
    similarity = cosine_similarity(tfidf_matrix[0], tfidf_matrix[1])

    # similarity is between 0 and 1 — multiply by 100 for percentage
    score = round(float(similarity[0][0]) * 100, 2)

    return score


def rank_resumes(results: list) -> list:
    """
    Sorts a list of resume result dictionaries by score (highest first).
    
    results: list of dicts, each with a 'score' key
    returns: sorted list
    """
    # sorted() returns a new list sorted by the 'score' key
    # reverse=True means highest score comes first
    return sorted(results, key=lambda x: x["score"], reverse=True)
