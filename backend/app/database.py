import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import settings


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(settings.database_path)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    Path(settings.database_path).parent.mkdir(exist_ok=True)
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                file_name TEXT NOT NULL,
                job_summary TEXT NOT NULL,
                match_score REAL NOT NULL,
                matched_skills TEXT NOT NULL,
                missing_skills TEXT NOT NULL,
                payload TEXT NOT NULL
            )
            """
        )


def save_analysis(payload: dict[str, Any]) -> int:
    created_at = datetime.now(timezone.utc).isoformat()
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO analyses (
                created_at,
                file_name,
                job_summary,
                match_score,
                matched_skills,
                missing_skills,
                payload
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                created_at,
                payload["file_name"],
                payload["job_summary"],
                payload["match_score"],
                json.dumps(payload["matched_skills"]),
                json.dumps(payload["missing_skills"]),
                json.dumps(payload),
            ),
        )
        return int(cursor.lastrowid)


def list_analyses() -> list[dict[str, Any]]:
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, created_at, file_name, job_summary, match_score,
                   matched_skills, missing_skills
            FROM analyses
            ORDER BY created_at DESC
            """
        ).fetchall()

    return [
        {
            "id": row["id"],
            "created_at": row["created_at"],
            "file_name": row["file_name"],
            "job_summary": row["job_summary"],
            "match_score": row["match_score"],
            "matched_skills": json.loads(row["matched_skills"]),
            "missing_skills": json.loads(row["missing_skills"]),
        }
        for row in rows
    ]


def get_analysis(analysis_id: int) -> dict[str, Any] | None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT created_at, payload FROM analyses WHERE id = ?",
            (analysis_id,),
        ).fetchone()

    if row is None:
        return None

    payload = json.loads(row["payload"])
    payload["id"] = analysis_id
    payload["created_at"] = row["created_at"]
    payload["raw_payload"] = payload.copy()
    return payload
