import pytest

from matching.scoring import PURPOSE_WEIGHTS, compatibility_score, legacy_score, normalize_purpose

def test_legacy_formula_is_unchanged():
    assert legacy_score(80, 60, 50) == 67.0

def test_purpose_weights_sum_to_one():
    for weights in PURPOSE_WEIGHTS.values():
        assert sum(weights.values()) == pytest.approx(1.0)

def test_study_partner_weights_and_missing_data_renormalize():
    assert normalize_purpose("Study Partner") == "study_partner"
    # With only text and location available the remaining weights are rescaled.
    assert compatibility_score({"text": 80, "location": 40, "skills": None,
                                "goals": None, "availability": None}, "study_partner") == pytest.approx(70.0)

def test_all_missing_components_score_zero():
    assert compatibility_score({"text": None}, "project_partner") == 0.0

def test_invalid_purpose_is_rejected():
    with pytest.raises(ValueError):
        compatibility_score({}, "unknown-purpose")
