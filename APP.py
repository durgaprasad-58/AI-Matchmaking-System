"""Backward-compatible Streamlit entry point with optional MySQL profile loading."""
from __future__ import annotations
import os
import pandas as pd
from dotenv import load_dotenv
from matching.location import location_score
from matching.personality import MBTI_SCORES, mbti_score
from matching.recommendation import RecommendationEngine
from matching.scoring import PURPOSE_WEIGHTS, compatibility_score, legacy_score, score_components
from matching.text_similarity import fit_tfidf, text_similarity

load_dotenv()

def _load_users():
    if os.getenv("DATABASE_BACKEND", "csv").strip().casefold() == "mysql":
        from database.profile_loader import load_profiles
        return load_profiles()
    return pd.read_csv("user.csv")

users = _load_users()
feedback = pd.read_csv("feedback.csv")
engine = RecommendationEngine(users)
w1, w2, w3 = 0.5, 0.3, 0.2
tfidf_vectorizer, tfidf_matrix = fit_tfidf([row for _, row in users.iterrows()])

def compatibility(user1, user2, purpose="legacy"):
    return engine.compatibility(user1, user2, purpose)

def top_matches(user_id, limit=5):
    return engine.top_matches(user_id, limit)

def run_app():
    import streamlit as st
    st.set_page_config(page_title="AI Matchmaking System", layout="wide")
    st.title("💖 AI Matchmaking Recommendation System")
    st.write("Find the top 5 compatible matches.")
    selected_user = st.selectbox("Select User ID", users["user_id"])
    if st.button("Find Matches"):
        matches = top_matches(selected_user)
        result = pd.DataFrame(matches, columns=["Matched User", "Compatibility Score"])
        st.success(f"Top Matches for {selected_user}")
        st.dataframe(result, use_container_width=True)
        st.bar_chart(result.set_index("Matched User"))
        user_info = users[users["user_id"] == selected_user]
        st.subheader("Selected User Profile")
        st.dataframe(user_info[["name", "location", "profession", "MBTI"]])

if __name__ == "__main__":
    run_app()
