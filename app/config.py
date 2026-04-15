from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
APP_DIR = BASE_DIR / "app"
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = APP_DIR / "uploads"
STATIC_DIR = APP_DIR / "static"
TEMPLATE_DIR = APP_DIR / "templates"
DB_PATH = DATA_DIR / "civic_ai.db"

for folder in (DATA_DIR, UPLOAD_DIR, STATIC_DIR, TEMPLATE_DIR):
    folder.mkdir(parents=True, exist_ok=True)

AREA_LABELS = [
    "Ward 1 - Market",
    "Ward 2 - School Zone",
    "Ward 3 - Bus Park",
    "Ward 4 - Hospital Road",
    "Ward 5 - Residential",
    "Ward 6 - Industrial",
    "Ward 7 - Riverside",
    "Ward 8 - Main Chowk",
]

ISSUE_LABELS = [
    "Road Damage / Pothole",
    "Garbage / Waste Overflow",
    "Streetlight Failure",
    "Water Leakage / Drainage",
    "Traffic Congestion",
    "Public Safety",
    "Other Civic Issue",
]

URGENT_WORDS = {
    "urgent",
    "danger",
    "dangerous",
    "accident",
    "injury",
    "emergency",
    "blocked",
    "unsafe",
    "dark",
    "broken",
    "overflow",
    "flooded",
    "fire",
    "wire",
    "collapse",
    "school",
    "hospital",
    "children",
    "ambulance",
}
