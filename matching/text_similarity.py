"""TF-IDF profile text similarity."""
from __future__ import annotations

from typing import Any, Sequence

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .preprocessing import profile_text

def fit_tfidf(profiles: Sequence[Any], vectorizer: TfidfVectorizer | None = None):
    """Fit TF-IDF on summary/about-me text; empty corpora map to zero vectors."""
    vectorizer = vectorizer or TfidfVectorizer(stop_words="english")
    texts = [profile_text(profile) for profile in profiles]
    try:
        matrix = vectorizer.fit_transform(texts)
    except ValueError:  # Empty vocabulary when all profile text is blank/stopwords.
        matrix = None
    return vectorizer, matrix

def text_similarity(matrix, first_index: int, second_index: int) -> float:
    if matrix is None:
        return 0.0
    result = cosine_similarity(matrix[first_index], matrix[second_index])[0, 0]
    return float(result * 100.0)

def text_similarity_between(first: Any, second: Any) -> float:
    """Convenience helper for two profiles, using the same TF-IDF cosine measure."""
    _, matrix = fit_tfidf([first, second])
    return text_similarity(matrix, 0, 1)
