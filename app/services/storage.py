from __future__ import annotations

import sqlite3
from typing import Any

from app.db import get_connection


def insert_complaint(record: dict[str, Any]) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO complaints (
                complaint_id, submitted_at, area, complaint_text, issue_label, issue_confidence,
                priority_label, priority_score, repeated_reports, urgent_word_count,
                similar_area_issue_count, has_image, image_filename,
                vision_label, vision_confidence, vision_severity, formal_report
            ) VALUES (
                :complaint_id, :submitted_at, :area, :complaint_text, :issue_label, :issue_confidence,
                :priority_label, :priority_score, :repeated_reports, :urgent_word_count,
                :similar_area_issue_count, :has_image, :image_filename,
                :vision_label, :vision_confidence, :vision_severity, :formal_report
            )
            """,
            record,
        )
        conn.commit()


def fetch_recent_complaints(limit: int = 10) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM complaints ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def count_similar_area_issues(area: str, issue_label: str) -> int:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS count FROM complaints WHERE area = ? AND issue_label = ?",
            (area, issue_label),
        ).fetchone()
    return int(row["count"])


def fetch_all_complaints() -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM complaints ORDER BY id DESC").fetchall()
    return [dict(row) for row in rows]
