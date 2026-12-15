"""Parameterized CRUD repositories for user profiles and feedback."""
from __future__ import annotations
from typing import Any
from mysql.connector import MySQLConnection
from .connection import transaction

_PROFILE_FIELDS = {
    "display_name", "age", "profession", "education", "experience_years",
    "location", "professional_summary", "about_me", "mbti",
    "online_preference", "visibility", "discovery_enabled",
}

class UserRepository:
    def __init__(self, connection: MySQLConnection):
        self.connection = connection

    def create_user(self, *, email: str | None, password_hash: str | None,
                    profile: dict[str, Any], legacy_user_id: str | None = None) -> int:
        display_name = profile.get("display_name") or profile.get("name")
        if not display_name:
            raise ValueError("profile.display_name is required")
        with transaction(self.connection):
            cursor = self.connection.cursor()
            try:
                cursor.execute(
                    "INSERT INTO users (legacy_user_id, email, password_hash) VALUES (%s, %s, %s)",
                    (legacy_user_id, email, password_hash),
                )
                user_id = cursor.lastrowid
                fields = {key: profile.get(key) for key in _PROFILE_FIELDS if key in profile}
                fields["display_name"] = display_name
                columns = ", ".join(["user_id", *fields.keys()])
                placeholders = ", ".join(["%s"] * (len(fields) + 1))
                cursor.execute(f"INSERT INTO profiles ({columns}) VALUES ({placeholders})",
                               (user_id, *fields.values()))
                cursor.execute("INSERT INTO user_preferences (user_id) VALUES (%s)", (user_id,))
                return user_id
            finally:
                cursor.close()

    def get_user(self, user_id: int) -> dict[str, Any] | None:
        cursor = self.connection.cursor(dictionary=True)
        try:
            cursor.execute(
                """SELECT u.id, u.legacy_user_id, u.email, u.password_hash, u.is_active,
                          u.created_at, u.updated_at, p.display_name, p.age, p.profession,
                          p.education, p.experience_years, p.location, p.professional_summary,
                          p.about_me, p.mbti, p.online_preference, p.visibility, p.discovery_enabled
                   FROM users u LEFT JOIN profiles p ON p.user_id = u.id WHERE u.id = %s""",
                (user_id,),
            )
            return cursor.fetchone()
        finally:
            cursor.close()

    def get_user_by_email(self, email: str) -> dict[str, Any] | None:
        cursor = self.connection.cursor(dictionary=True)
        try:
            cursor.execute("SELECT id, email, password_hash, is_active FROM users WHERE email = %s",
                           (email,))
            return cursor.fetchone()
        finally:
            cursor.close()

    def list_users(self, *, limit: int = 100, offset: int = 0) -> list[dict[str, Any]]:
        if limit < 1 or offset < 0:
            raise ValueError("limit must be positive and offset non-negative")
        cursor = self.connection.cursor(dictionary=True)
        try:
            cursor.execute(
                """SELECT u.id, u.legacy_user_id, u.email, u.is_active,
                          p.display_name, p.location, p.profession
                   FROM users u LEFT JOIN profiles p ON p.user_id = u.id
                   ORDER BY u.id LIMIT %s OFFSET %s""",
                (limit, offset),
            )
            return cursor.fetchall()
        finally:
            cursor.close()

    def update_user(self, user_id: int, *, email: str | None = None,
                    password_hash: str | None = None, is_active: bool | None = None,
                    profile: dict[str, Any] | None = None) -> bool:
        with transaction(self.connection):
            cursor = self.connection.cursor()
            try:
                assignments, params = [], []
                for column, val in (("email", email), ("password_hash", password_hash),
                                    ("is_active", is_active)):
                    if val is not None:
                        assignments.append(f"{column} = %s")
                        params.append(val)
                if assignments:
                    params.append(user_id)
                    cursor.execute(f"UPDATE users SET {', '.join(assignments)} WHERE id = %s", tuple(params))
                if profile:
                    fields = {key: val for key, val in profile.items() if key in _PROFILE_FIELDS}
                    if fields:
                        cursor.execute(
                            f"UPDATE profiles SET {', '.join(f'{key} = %s' for key in fields)} WHERE user_id = %s",
                            (*fields.values(), user_id),
                        )
                return self.get_user(user_id) is not None
            finally:
                cursor.close()

    def delete_user(self, user_id: int) -> bool:
        with transaction(self.connection):
            cursor = self.connection.cursor()
            try:
                cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
                return cursor.rowcount == 1
            finally:
                cursor.close()

class FeedbackRepository:
    ACTIONS = {"accepted", "rejected", "connected", "not_interested"}

    def __init__(self, connection: MySQLConnection):
        self.connection = connection

    def create_feedback(self, *, user_id: int, matched_user_id: int, action: str,
                        rating: int | None = None, comments: str | None = None) -> int:
        action = action.casefold()
        if action not in self.ACTIONS:
            raise ValueError("Unsupported feedback action")
        with transaction(self.connection):
            cursor = self.connection.cursor()
            try:
                cursor.execute(
                    "INSERT INTO feedback (user_id, matched_user_id, action, rating, comments) "
                    "VALUES (%s, %s, %s, %s, %s)",
                    (user_id, matched_user_id, action, rating, comments),
                )
                return cursor.lastrowid
            finally:
                cursor.close()

    def get_feedback(self, feedback_id: int) -> dict[str, Any] | None:
        cursor = self.connection.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT id, user_id, matched_user_id, action, rating, comments, created_at "
                "FROM feedback WHERE id = %s", (feedback_id,))
            return cursor.fetchone()
        finally:
            cursor.close()

    def update_feedback(self, feedback_id: int, *, action: str | None = None,
                        rating: int | None = None, comments: str | None = None) -> bool:
        updates, params = [], []
        if action is not None:
            action = action.casefold()
            if action not in self.ACTIONS:
                raise ValueError("Unsupported feedback action")
            updates.append("action = %s")
            params.append(action)
        if rating is not None:
            updates.append("rating = %s")
            params.append(rating)
        if comments is not None:
            updates.append("comments = %s")
            params.append(comments)
        if not updates:
            return self.get_feedback(feedback_id) is not None
        with transaction(self.connection):
            cursor = self.connection.cursor()
            try:
                params.append(feedback_id)
                cursor.execute(f"UPDATE feedback SET {', '.join(updates)} WHERE id = %s", tuple(params))
                return cursor.rowcount == 1 or self.get_feedback(feedback_id) is not None
            finally:
                cursor.close()

    def delete_feedback(self, feedback_id: int) -> bool:
        with transaction(self.connection):
            cursor = self.connection.cursor()
            try:
                cursor.execute("DELETE FROM feedback WHERE id = %s", (feedback_id,))
                return cursor.rowcount == 1
            finally:
                cursor.close()
