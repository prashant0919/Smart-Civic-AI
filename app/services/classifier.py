from __future__ import annotations

import re
from dataclasses import dataclass

from app.config import URGENT_WORDS


CATEGORY_KEYWORDS = {
    "Road Damage / Pothole": {
        "pothole", "road", "crack", "damaged road", "broken road", "uneven", "sink", "hole"
    },
    "Garbage / Waste Overflow": {
        "garbage", "waste", "overflow", "trash", "bins", "smell", "unclean", "dumped"
    },
    "Streetlight Failure": {
        "streetlight", "light", "lights", "lamp", "dark", "lighting", "pole"
    },
    "Water Leakage / Drainage": {
        "water", "drain", "drainage", "leak", "leakage", "sewage", "flooded", "stagnant"
    },
    "Traffic Congestion": {
        "traffic", "jam", "signal", "congestion", "parking", "vehicles", "ambulance"
    },
    "Public Safety": {
        "manhole", "wire", "unsafe", "hazard", "debris", "railing", "collapse", "injury"
    },
}

ISSUE_BASE_SCORES = {
    "Road Damage / Pothole": 4,
    "Garbage / Waste Overflow": 3,
    "Streetlight Failure": 4,
    "Water Leakage / Drainage": 4,
    "Traffic Congestion": 3,
    "Public Safety": 5,
    "Other Civic Issue": 2,
}

SENSITIVE_AREA_TOKENS = {"School", "Hospital"}


@dataclass
class IssuePrediction:
    label: str
    confidence: float
    matched_terms: list[str]
    vision_verified: bool = False


@dataclass
class PriorityPrediction:
    label: str
    score: float
    urgent_word_count: int
    reasons: list[str]
    vision_severity: str | None = None


WORD_PATTERN = re.compile(r"\b[\w'-]+\b")


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def tokenize(text: str) -> list[str]:
    return WORD_PATTERN.findall(normalize_text(text))


def count_urgent_words(text: str) -> int:
    tokens = set(tokenize(text))
    return len(tokens & URGENT_WORDS)


def classify_issue(complaint_text: str, vision_label: str | None = None) -> IssuePrediction:
    lowered = normalize_text(complaint_text)
    best_label = "Other Civic Issue"
    best_hits: list[str] = []

    # Text-based classification
    for label, keywords in CATEGORY_KEYWORDS.items():
        matches = sorted([keyword for keyword in keywords if keyword in lowered])
        if len(matches) > len(best_hits):
            best_label = label
            best_hits = matches

    vision_verified = False
    # If vision analysis is available, use it to verify or correct
    if vision_label and vision_label != "No Issue Found":
        if best_label == "Other Civic Issue" or best_label == "No Issue Found":
            best_label = vision_label
        elif vision_label == best_label:
            vision_verified = True

    if best_hits:
        confidence = min(0.62 + 0.12 * len(best_hits), 0.97)
    else:
        confidence = 0.50

    if vision_verified:
        confidence = min(confidence + 0.15, 0.99)

    return IssuePrediction(
        label=best_label, 
        confidence=round(confidence, 2), 
        matched_terms=best_hits,
        vision_verified=vision_verified
    )


def predict_priority(
    complaint_text: str,
    area: str,
    repeated_reports: int,
    issue_label: str,
    has_image: bool,
    similar_area_issue_count: int,
    vision_severity: str | None = None,
) -> PriorityPrediction:
    score = ISSUE_BASE_SCORES.get(issue_label, 2)
    reasons: list[str] = [f"Base severity for {issue_label}"]

    urgent_word_count = count_urgent_words(complaint_text)
    if urgent_word_count:
        score += min(urgent_word_count, 3)
        reasons.append(f"Urgent words detected: {urgent_word_count}")

    if repeated_reports > 0:
        score += min(repeated_reports, 3)
        reasons.append(f"Repeated reports: {repeated_reports}")

    if has_image:
        score += 1
        reasons.append("Image evidence attached")
        
    if vision_severity:
        if vision_severity == "High":
            score += 3
            reasons.append("Vision AI: Severe hazard detected")
        elif vision_severity == "Medium":
            score += 1
            reasons.append("Vision AI: Moderate hazard detected")

    if similar_area_issue_count > 0:
        score += 1
        reasons.append(f"Similar complaint exists in same area: {similar_area_issue_count}")

    if any(token in area for token in SENSITIVE_AREA_TOKENS):
        score += 1
        reasons.append("Sensitive area detected")

    lowered = normalize_text(complaint_text)
    if any(token in lowered for token in {"night", "dark", "children", "school", "hospital", "ambulance"}):
        score += 1
        reasons.append("Critical context terms detected")

    if score >= 8:
        label = "High"
    elif score >= 5:
        label = "Medium"
    else:
        label = "Low"

    return PriorityPrediction(
        label=label,
        score=float(score),
        urgent_word_count=urgent_word_count,
        reasons=reasons,
        vision_severity=vision_severity
    )
