"""Load public, discoverable MySQL profiles into the recommender DataFrame format."""
from __future__ import annotations
import pandas as pd
from .connection import connect

def load_profiles() -> pd.DataFrame:
    query = """
        SELECT COALESCE(u.legacy_user_id, CAST(u.id AS CHAR)) AS user_id,
               p.display_name AS name, p.age, p.location, p.profession,
               p.experience_years AS exp_years, p.professional_summary, p.about_me,
               p.mbti AS MBTI,
               COALESCE((SELECT GROUP_CONCAT(s.name SEPARATOR '|') FROM user_skills us
                         JOIN skills s ON s.id=us.skill_id WHERE us.user_id=u.id),'') AS skills,
               COALESCE((SELECT GROUP_CONCAT(s.name SEPARATOR '|') FROM user_skills us
                         JOIN skills s ON s.id=us.skill_id
                         WHERE us.user_id=u.id AND us.can_teach=TRUE),'') AS skills_to_teach,
               COALESCE((SELECT GROUP_CONCAT(s.name SEPARATOR '|') FROM user_skills us
                         JOIN skills s ON s.id=us.skill_id
                         WHERE us.user_id=u.id AND us.wants_to_learn=TRUE),'') AS skills_to_learn,
               COALESCE((SELECT GROUP_CONCAT(i.name SEPARATOR '|') FROM user_interests ui
                         JOIN interests i ON i.id=ui.interest_id WHERE ui.user_id=u.id),'') AS interests,
               COALESCE((SELECT GROUP_CONCAT(g.name SEPARATOR '|') FROM user_goals ug
                         JOIN goals g ON g.id=ug.goal_id WHERE ug.user_id=u.id),'') AS goals,
               COALESCE((SELECT GROUP_CONCAT(mp.code SEPARATOR '|') FROM user_purposes up
                         JOIN match_purposes mp ON mp.id=up.purpose_id WHERE up.user_id=u.id),'') AS purposes,
               COALESCE((SELECT GROUP_CONCAT(DISTINCT av.weekday SEPARATOR '|')
                         FROM availability av WHERE av.user_id=u.id),'') AS available_days,
               COALESCE((SELECT GROUP_CONCAT(DISTINCT CONCAT(
                         TIME_FORMAT(av.start_time,'%H:%i'),'-',TIME_FORMAT(av.end_time,'%H:%i'),
                         '@',av.timezone) SEPARATOR '|')
                         FROM availability av WHERE av.user_id=u.id),'') AS time_slots
        FROM users u JOIN profiles p ON p.user_id=u.id
        WHERE u.is_active=TRUE AND p.discovery_enabled=TRUE AND p.visibility='public'
        ORDER BY u.id
    """
    connection = connect()
    try:
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute(query)
            return pd.DataFrame(cursor.fetchall())
        finally:
            cursor.close()
    finally:
        connection.close()
