# Smart Civic AI — Simple Rebuild

This is a cleaner and easier-to-run version of the original Smart Civic AI project.

## What changed from the original

- No model training step
- No heavy `torch` / `transformers` dependencies
- No synthetic dataset generation requirement
- No CSV-based storage
- Uses **SQLite** for persistence
- Uses **transparent rule-based classification** and **priority scoring**
- Keeps the useful project features:
  - complaint submission
  - voice-to-text in browser
  - image upload
  - issue classification
  - priority prediction
  - formal report generation
  - simple dashboard

## Tech stack

- FastAPI
- Jinja2 templates
- SQLite (built-in Python)
- Vanilla HTML/CSS/JS
- Chart.js via CDN

## Project structure

```text
smart_civic_ai_simple/
├── app/
│   ├── main.py
│   ├── db.py
│   ├── config.py
│   ├── services/
│   │   ├── classifier.py
│   │   ├── dashboard.py
│   │   ├── report.py
│   │   └── storage.py
│   ├── static/
│   │   └── styles.css
│   ├── templates/
│   │   └── index.html
│   └── uploads/
├── data/
│   └── civic_ai.db
├── requirements.txt
└── README.md
```

## How to run

### 1. Create virtual environment

```bash
python -m venv .venv
```

### 2. Activate environment

**Windows**
```bash
.venv\Scripts\activate
```

**Linux / macOS**
```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the server

```bash
uvicorn app.main:app --reload
```

### 5. Open in browser

```text
http://127.0.0.1:8000
```

## Why this version is better for implementation

- easier to understand
- easier to explain in viva
- fewer installation errors
- no GPU or model download needed
- all business logic is readable and editable
- easy to extend later with real ML models

## How the current intelligence works

### 1. Issue classification
The app checks complaint text against keyword groups such as:
- pothole / road / crack
- garbage / waste / smell
- streetlight / dark / lamp
- drainage / leak / sewage
- traffic / jam / signal
- safety / wire / manhole

The category with the most keyword matches is selected.

### 2. Priority scoring
Priority is computed from a simple score using:
- issue severity base score
- urgent words in complaint text
- repeated report count
- whether image evidence is attached
- whether the area is sensitive (school / hospital)
- whether similar complaints already exist in the same area

### 3. Formal report generation
A clean municipal-style summary is generated from a template.

## Suggested future upgrades

- replace keyword rules with a trained text classifier
- add OCR or image analysis for evidence photos
- add login/admin role support
- add map-based issue clustering
- add multilingual complaints
- add API endpoints for mobile app integration
