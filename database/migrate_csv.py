"""Idempotently migrate legacy user.csv and feedback.csv into MySQL."""
from __future__ import annotations
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from typing import Any
from .connection import connect, transaction

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = Path(__file__).with_name("schema.sql")

def _split_values(value: Any) -> list[str]:
    if value is None:
        return []
    return [part.strip() for part in re.split(r"[,;|\n]", str(value)) if part.strip()]

def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

def initialize_schema(connection) -> None:
    statements = [part.strip() for part in SCHEMA.read_text(encoding="utf-8").split(";") if part.strip()]
    cursor = connection.cursor()
    try:
        for statement in statements:
            cursor.execute(statement)
        connection.commit()
    finally:
        cursor.close()

def _get_or_create_interest(cursor, name: str) -> int:
    normalized = name.casefold()
    cursor.execute(
        "INSERT INTO interests (name, normalized_name) VALUES (%s, %s) "
        "ON DUPLICATE KEY UPDATE id = LAST_INSERT_ID(id)", (name, normalized))
    if cursor.lastrowid:
        return int(cursor.lastrowid)
    cursor.execute("SELECT id FROM interests WHERE normalized_name = %s", (normalized,))
    return int(cursor.fetchone()[0])

def _int_or_none(raw):
    return None if raw is None or not str(raw).strip() else int(raw)

def _decimal_or_none(raw):
    return None if raw is None or not str(raw).strip() else float(raw)

def _source_timestamp(raw: str | None) -> datetime:
    if raw and raw.strip():
        parsed = datetime.fromisoformat(raw.strip().replace("Z", "+00:00"))
        return parsed.replace(tzinfo=parsed.tzinfo or timezone.utc).astimezone(timezone.utc).replace(tzinfo=None)
    return datetime.now(timezone.utc).replace(tzinfo=None)

def migrate_csv(user_csv: Path, feedback_csv: Path, connection) -> dict[str, int]:
    users = _read_csv(user_csv)
    feedback_rows = _read_csv(feedback_csv)
    with transaction(connection):
        cursor = connection.cursor()
        try:
            user_ids = {}
            for row in users:
                legacy_id = (row.get("user_id") or "").strip()
                name = (row.get("name") or "").strip()
                if not legacy_id or not name:
                    raise ValueError(f"User row missing user_id or name: {row}")
                cursor.execute(
                    "INSERT INTO users (legacy_user_id) VALUES (%s) "
                    "ON DUPLICATE KEY UPDATE id = LAST_INSERT_ID(id)", (legacy_id,))
                user_id = int(cursor.lastrowid)
                user_ids[legacy_id] = user_id
                cursor.execute(
                    """INSERT INTO profiles
                       (user_id, display_name, age, profession, experience_years, location,
                        professional_summary, about_me, mbti)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                       ON DUPLICATE KEY UPDATE user_id = VALUES(user_id)""",
                    (user_id, name, _int_or_none(row.get("age")), row.get("profession") or None,
                     _decimal_or_none(row.get("exp_years") or row.get("experience_years")),
                     row.get("location") or None, row.get("professional_summary") or None,
                     row.get("about_me") or None, row.get("MBTI") or row.get("mbti") or None))
                cursor.execute("INSERT IGNORE INTO user_preferences (user_id) VALUES (%s)", (user_id,))
                for interest in _split_values(row.get("interests") or row.get("intrests")):
                    interest_id = _get_or_create_interest(cursor, interest)
                    cursor.execute("INSERT IGNORE INTO user_interests (user_id, interest_id) VALUES (%s, %s)",
                                   (user_id, interest_id))

            occurrences = {}
            for row in feedback_rows:
                source, target = (row.get("user_id") or "").strip(), (row.get("matched_user_id") or "").strip()
                if source not in user_ids or target not in user_ids:
                    raise ValueError(f"Feedback references unknown user: {row}")
                if source == target:
                    raise ValueError(f"Self-feedback row cannot be migrated: {row}")
                raw_action = (row.get("action") or "").strip().casefold()
                if raw_action in {"1", "true", "accepted", "accept"}:
                    action = "accepted"
                elif raw_action in {"0", "false", "rejected", "reject"}:
                    action = "rejected"
                elif raw_action == "connected":
                    action = "connected"
                elif raw_action in {"not_interested", "not interested"}:
                    action = "not_interested"
                else:
                    raise ValueError(f"Unknown feedback action: {raw_action}")
                source_time = (row.get("timestamp") or "").strip()
                stable_row = json.dumps([source, target, raw_action, source_time],
                                        ensure_ascii=False, separators=(",", ":"))
                digest = hashlib.sha256(stable_row.encode("utf-8")).hexdigest()
                occurrence = occurrences.get(digest, 0)
                occurrences[digest] = occurrence + 1
                source_key = f"legacy:{digest}:{occurrence}"
                cursor.execute(
                    """INSERT IGNORE INTO feedback
                       (user_id, matched_user_id, action, legacy_source_key, created_at)
                       VALUES (%s, %s, %s, %s, %s)""",
                    (user_ids[source], user_ids[target], action, source_key, _source_timestamp(source_time)))
        finally:
            cursor.close()
    return {"users_in_csv": len(users), "feedback_in_csv": len(feedback_rows)}

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--users", type=Path, default=ROOT / "user.csv")
    parser.add_argument("--feedback", type=Path, default=ROOT / "feedback.csv")
    args = parser.parse_args()
    connection = connect()
    try:
        initialize_schema(connection)
        print("CSV migration complete (idempotent).")
        print(json.dumps(migrate_csv(args.users, args.feedback, connection), indent=2))
    finally:
        connection.close()

if __name__ == "__main__":
    main()
