import pandas as pd
import pytest

from matching.availability import availability_compatibility
from matching.goal_matching import goal_similarity
from matching.location import location_compatibility, location_score
from matching.personality import mbti_score
from matching.recommendation import RecommendationEngine
from matching.skill_matching import skill_compatibility
from matching.text_similarity import text_similarity_between

def test_tfidf_similarity_identical_profiles_is_one_hundred():
    profile = {"professional_summary": "Python data science", "about_me": "I enjoy building useful tools"}
    assert text_similarity_between(profile, profile) == pytest.approx(100.0)

def test_skill_overlap_and_reciprocal_teaching():
    first = {"skills": "python, sql", "skills_to_teach": "python", "skills_to_learn": "design"}
    second = {"skills": "sql, design", "skills_to_teach": "design", "skills_to_learn": "python"}
    assert skill_compatibility(first, second) > 0

def test_goal_similarity_and_missing_values():
    assert goal_similarity({"goals": "learn Python, build portfolio"}, {"goals": "learn Python"}) > 0
    assert goal_similarity({}, {}) is None

def test_availability_overlap():
    a = {"available_days": "Monday, Tuesday", "time_slots": "evening"}
    b = {"available_days": "Tuesday, Wednesday", "time_slots": "evening"}
    assert availability_compatibility(a, b) == pytest.approx(50.0)

def test_location_preserves_legacy_rule_and_unknown_is_optional():
    assert location_score("Pune", "Pune") == 100
    assert location_score("Pune", "Delhi") == 50
    assert location_compatibility({}, {}) is None

def test_mbti_legacy_rules():
    assert mbti_score("INTJ", "ENFP") == 100
    assert mbti_score("INFJ", "ENTP") == 95
    assert mbti_score("ISTJ", "ISTJ") == 60

def test_engine_returns_sorted_top_five_without_self():
    users = pd.DataFrame([
        {"user_id": f"U{i}", "professional_summary": f"Python project {i}",
         "about_me": "learning together", "MBTI": "INTJ", "location": "Pune"}
        for i in range(7)
    ])
    results = RecommendationEngine(users).top_matches("U0")
    assert len(results) == 5
    assert all(uid != "U0" for uid, _ in results)
    assert [score for _, score in results] == sorted((score for _, score in results), reverse=True)

def test_engine_rejects_unknown_user():
    engine = RecommendationEngine(pd.DataFrame([{"user_id": "U1", "about_me": "reader"}]))
    with pytest.raises(KeyError):
        engine.top_matches("missing")
