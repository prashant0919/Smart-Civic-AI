import sqlite3
from datetime import datetime
from typing import Iterable

from .config import DB_PATH


CREATE_COMPLAINTS_TABLE = """
CREATE TABLE IF NOT EXISTS complaints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint_id TEXT NOT NULL UNIQUE,
    submitted_at TEXT NOT NULL,
    area TEXT NOT NULL,
    complaint_text TEXT NOT NULL,
    issue_label TEXT NOT NULL,
    issue_confidence REAL NOT NULL,
    priority_label TEXT NOT NULL,
    priority_score REAL NOT NULL,
    repeated_reports INTEGER NOT NULL DEFAULT 0,
    urgent_word_count INTEGER NOT NULL DEFAULT 0,
    similar_area_issue_count INTEGER NOT NULL DEFAULT 0,
    has_image INTEGER NOT NULL DEFAULT 0,
    image_filename TEXT,
    vision_label TEXT,
    vision_confidence REAL,
    vision_severity TEXT,
    formal_report TEXT NOT NULL
)
"""


SEED_ROWS = [
    (
        "CIV-0001",
        "2026-04-01 09:20:00",
        "Ward 2 - School Zone",
        "Large pothole near the school gate is dangerous for bikes and children.",
        "Road Damage / Pothole",
        0.92,
        "High",
        8.0,
        2,
        3,
        1,
        0,
        None,
        "A civic complaint has been registered for Ward 2 - School Zone regarding road damage near the school gate. The issue has been categorized as high priority due to safety risk for school traffic and children. Immediate inspection and repair are recommended.",
    ),
    (
        "CIV-0002",
        "2026-04-02 19:05:00",
        "Ward 4 - Hospital Road",
        "Streetlights are not working near hospital road and the area is very dark.",
        "Streetlight Failure",
        0.88,
        "High",
        7.0,
        1,
        2,
        0,
        0,
        None,
        "A civic complaint has been logged for Ward 4 - Hospital Road concerning failed streetlights. The issue is marked high priority because the dark zone affects public movement and hospital access during evening hours.",
    ),
    (
        "CIV-0003",
        "2026-04-03 11:10:00",
        "Ward 1 - Market",
        "Garbage bins are overflowing in the market and there is a bad smell.",
        "Garbage / Waste Overflow",
        0.90,
        "Medium",
        5.0,
        1,
        1,
        0,
        0,
        None,
        "A civic complaint has been recorded for Ward 1 - Market regarding garbage overflow in the public market area. The complaint is categorized as medium priority due to sanitation and pedestrian inconvenience.",
    )
]


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database() -> None:
    with get_connection() as conn:
        conn.execute(CREATE_COMPLAINTS_TABLE)
        existing_count = conn.execute("SELECT COUNT(*) AS count FROM complaints").fetchone()["count"]
        if existing_count == 0:
            conn.executemany(
                """
                INSERT INTO complaints (
                    complaint_id, submitted_at, area, complaint_text, issue_label, issue_confidence,
                    priority_label, priority_score, repeated_reports, urgent_word_count,
                    similar_area_issue_count, has_image, image_filename, 
                    vision_label, vision_confidence, vision_severity, formal_report
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [row[:-1] + (None, None, None, row[-1]) for row in SEED_ROWS],
            )
        conn.commit()


def next_complaint_id() -> str:
    with get_connection() as conn:
        row = conn.execute("SELECT COUNT(*) AS count FROM complaints").fetchone()
        next_number = int(row["count"]) + 1
    return f"CIV-{next_number:04d}"


def current_timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
