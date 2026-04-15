from __future__ import annotations

from collections import Counter
from typing import Any


def build_dashboard_payload(records: list[dict[str, Any]]) -> dict[str, Any]:
    issues = Counter(record["issue_label"] for record in records)
    priorities = Counter(record["priority_label"] for record in records)
    areas = Counter(record["area"] for record in records)

    timeline = Counter(record["submitted_at"][:10] for record in records)
    timeline_items = sorted(timeline.items())

    return {
        "issue_labels": list(issues.keys()),
        "issue_counts": list(issues.values()),
        "priority_labels": list(priorities.keys()),
        "priority_counts": list(priorities.values()),
        "area_labels": list(areas.keys()),
        "area_counts": list(areas.values()),
        "timeline_labels": [date for date, _ in timeline_items],
        "timeline_counts": [count for _, count in timeline_items],
        "total_complaints": len(records),
        "high_priority_count": priorities.get("High", 0),
    }
