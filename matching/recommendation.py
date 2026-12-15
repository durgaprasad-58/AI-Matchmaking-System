"""Recommendation engine over a pandas-like profile table."""
from __future__ import annotations

from .location import location_score
from .personality import mbti_score
from .scoring import compatibility_score, legacy_score, score_components, normalize_purpose
from .text_similarity import fit_tfidf, text_similarity
from .preprocessing import value
from .ranking import rank_candidates

class RecommendationEngine:
    def __init__(self, users):
        self.users = users.reset_index(drop=True).copy()
        self._profiles = [row for _, row in self.users.iterrows()]
        self._vectorizer, self._tfidf = fit_tfidf(self._profiles)
        self._indices = {}
        for index, profile in enumerate(self._profiles):
            user_id = value(profile, "user_id")
            if user_id in self._indices:
                raise ValueError(f"Duplicate user_id: {user_id}")
            self._indices[user_id] = index

    def _index(self, user_id):
        if user_id not in self._indices:
            raise KeyError(f"Unknown user_id: {user_id}")
        return self._indices[user_id]

    def compatibility(self, user1, user2, purpose="legacy"):
        i, j = self._index(user1), self._index(user2)
        first, second = self._profiles[i], self._profiles[j]
        text = text_similarity(self._tfidf, i, j)
        if normalize_purpose(purpose) == "legacy":
            # Match original case-sensitive MBTI and exact city equality semantics.
            mbti = mbti_score(value(first, "mbti"), value(second, "mbti"))
            loc = location_score(value(first, "location"), value(second, "location"))
            return legacy_score(text, mbti, loc)
        components = score_components(first, second, text_score=text)
        return compatibility_score(components, purpose)

    def recommend(self, user_id, purpose="legacy", limit=5):
        requester_index = self._index(user_id)
        candidates = []
        for index, profile in enumerate(self._profiles):
            candidate_id = value(profile, "user_id")
            if index == requester_index:
                continue
            components = score_components(
                self._profiles[requester_index], profile,
                text_score=text_similarity(self._tfidf, requester_index, index),
            )
            score = compatibility_score(components, purpose)
            reasons = [f"{name.replace('_', ' ').title()}: {value_:.0f}/100"
                       for name, value_ in components.items()
                       if value_ is not None and name in PURPOSE_WEIGHTS_FOR(purpose)]
            candidates.append({"user_id": candidate_id, "score": score,
                               "components": components, "reasons": reasons})
        return rank_candidates(candidates, limit)

    def top_matches(self, user_id, limit=5):
        """Return the historical list-of-tuples shape used by existing interfaces."""
        return [(item["user_id"], item["score"])
                for item in self.recommend(user_id, purpose="legacy", limit=limit)]

def PURPOSE_WEIGHTS_FOR(purpose):
    from .scoring import PURPOSE_WEIGHTS
    return PURPOSE_WEIGHTS[normalize_purpose(purpose)]
