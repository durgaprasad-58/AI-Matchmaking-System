"""MySQL integration tests; TEST_DB_* must point to a disposable test database."""
import csv
import os
from datetime import date
from pathlib import Path
import uuid

import pytest

from database.connection import connect
from database.migrate_csv import initialize_schema, migrate_csv
from database.repository import FeedbackRepository, UserRepository

@pytest.fixture(scope="session")
def db_connection():
    if not os.getenv("TEST_DB_NAME"):
        pytest.skip("Set TEST_DB_* to run MySQL integration tests.")
    connection = connect(test=True)
    initialize_schema(connection)
    yield connection
    connection.close()

@pytest.fixture
def repositories(db_connection):
    return UserRepository(db_connection), FeedbackRepository(db_connection)

def test_user_crud(repositories):
    users, _ = repositories
    token = uuid.uuid4().hex
    email = f"{token}@example.test"
    user_id = users.create_user(email=email, password_hash="test-hash",
                                profile={"display_name": "Test User", "location": "Pune"})
    try:
        assert users.get_user(user_id)["display_name"] == "Test User"
        assert users.get_user_by_email(email)["id"] == user_id
        assert any(row["id"] == user_id for row in users.list_users(limit=1000))
        assert users.update_user(user_id, is_active=False,
                                 profile={"location": "Mumbai", "profession": "Engineer"})
        updated = users.get_user(user_id)
        assert updated["is_active"] in (False, 0)
        assert updated["location"] == "Mumbai"
        assert updated["profession"] == "Engineer"
    finally:
        users.delete_user(user_id)
    assert users.get_user(user_id) is None

def test_feedback_crud(repositories):
    users, feedback = repositories
    token = uuid.uuid4().hex
    first = users.create_user(email=f"a-{token}@example.test", password_hash="hash",
                              profile={"display_name": "First"})
    second = users.create_user(email=f"b-{token}@example.test", password_hash="hash",
                               profile={"display_name": "Second"})
    try:
        feedback_id = feedback.create_feedback(user_id=first, matched_user_id=second,
                                               action="accepted", rating=4, comments="Good fit")
        assert feedback.get_feedback(feedback_id)["action"] == "accepted"
        assert feedback.update_feedback(feedback_id, action="connected", rating=5)
        changed = feedback.get_feedback(feedback_id)
        assert changed["action"] == "connected" and changed["rating"] == 5
        assert feedback.delete_feedback(feedback_id)
        assert feedback.get_feedback(feedback_id) is None
    finally:
        users.delete_user(first)
        users.delete_user(second)

def test_csv_migration_preserves_records_timestamps_and_is_idempotent(db_connection):
    root = Path(__file__).resolve().parents[1]
    user_path, feedback_path = root / "user.csv", root / "feedback.csv"
    users_csv = list(csv.DictReader(user_path.open(encoding="utf-8-sig", newline="")))
    feedback_csv = list(csv.DictReader(feedback_path.open(encoding="utf-8-sig", newline="")))
    result = migrate_csv(user_path, feedback_path, db_connection)

    cursor = db_connection.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM users WHERE legacy_user_id LIKE 'X%'")
        users_first = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM feedback WHERE legacy_source_key IS NOT NULL")
        feedback_first = cursor.fetchone()[0]
        first = feedback_csv[0]
        cursor.execute(
            """SELECT COUNT(*) FROM feedback f
               JOIN users u ON u.id=f.user_id
               JOIN users m ON m.id=f.matched_user_id
               WHERE u.legacy_user_id=%s AND m.legacy_user_id=%s
                 AND DATE(f.created_at)=%s""",
            (first["user_id"], first["matched_user_id"], first["timestamp"]),
        )
        timestamp_rows = cursor.fetchone()[0]
    finally:
        cursor.close()

    migrate_csv(user_path, feedback_path, db_connection)
    cursor = db_connection.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM users WHERE legacy_user_id LIKE 'X%'")
        users_second = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM feedback WHERE legacy_source_key IS NOT NULL")
        feedback_second = cursor.fetchone()[0]
    finally:
        cursor.close()

    assert result == {"users_in_csv": len(users_csv), "feedback_in_csv": len(feedback_csv)}
    assert users_first == users_second == len({row["user_id"] for row in users_csv})
    assert feedback_first == feedback_second == len(feedback_csv)
    assert timestamp_rows >= 1
