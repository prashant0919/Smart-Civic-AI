from __future__ import annotations

import json
import shutil
import uuid
from pathlib import Path

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import AREA_LABELS, STATIC_DIR, TEMPLATE_DIR, UPLOAD_DIR
from app.db import current_timestamp, initialize_database, next_complaint_id
from app.services.classifier import classify_issue, predict_priority
from app.services.dashboard import build_dashboard_payload
from app.services.report import build_formal_report
from app.services.storage import (
    count_similar_area_issues,
    fetch_all_complaints,
    fetch_recent_complaints,
    insert_complaint,
)
from app.services.vision import vision_analyzer

app = FastAPI(title="Smart Civic AI")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
templates = Jinja2Templates(directory=str(TEMPLATE_DIR))

initialize_database()


def save_upload(upload: UploadFile | None) -> str | None:
    if upload is None or not upload.filename:
        return None

    original_name = Path(upload.filename).name
    safe_name = "".join(char if char.isalnum() or char in ".-_" else "_" for char in original_name)
    filename = f"{uuid.uuid4().hex}_{safe_name}"
    destination = UPLOAD_DIR / filename

    with destination.open("wb") as buffer:
        shutil.copyfileobj(upload.file, buffer)

    return filename


def render_home(request: Request, result: dict | None = None) -> HTMLResponse:
    records = fetch_all_complaints()
    dashboard = build_dashboard_payload(records)
    recent_records = fetch_recent_complaints(limit=10)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "request": request,
            "areas": AREA_LABELS,
            "dashboard": dashboard,
            "recent_records": recent_records,
            "result": result,
            "chart_data_json": json.dumps(dashboard),
        },
    )


@app.get("/", response_class=HTMLResponse)
async def home(request: Request) -> HTMLResponse:
    return render_home(request)


@app.post("/submit", response_class=HTMLResponse)
async def submit_complaint(
    request: Request,
    area: str = Form(...),
    complaint_text: str = Form(...),
    repeated_reports: int = Form(0),
    image_file: UploadFile | None = File(default=None),
) -> HTMLResponse:
    cleaned_text = complaint_text.strip()
    complaint_id = next_complaint_id()

    image_filename = save_upload(image_file)
    has_image = bool(image_filename)
    
    # 1. Vision Analysis
    vision_result = None
    if has_image:
        image_path = UPLOAD_DIR / image_filename
        vision_result = vision_analyzer.analyze_image(image_path)

    # 2. Classification
    issue_prediction = classify_issue(
        cleaned_text, 
        vision_label=vision_result.label if vision_result else None
    )
    
    # 3. Priority Scoring
    similar_area_issue_count = count_similar_area_issues(area, issue_prediction.label)
    
    priority_prediction = predict_priority(
        complaint_text=cleaned_text,
        area=area,
        repeated_reports=repeated_reports,
        issue_label=issue_prediction.label,
        has_image=has_image,
        similar_area_issue_count=similar_area_issue_count,
        vision_severity=vision_result.severity_label if vision_result else None
    )

    # 4. Report Generation
    formal_report = build_formal_report(
        complaint_id=complaint_id,
        area=area,
        issue_label=issue_prediction.label,
        priority_label=priority_prediction.label,
        complaint_text=cleaned_text,
        repeated_reports=repeated_reports,
        has_image=has_image,
        similar_area_issue_count=similar_area_issue_count,
        vision_description=vision_result.description if vision_result else None
    )

    record = {
        "complaint_id": complaint_id,
        "submitted_at": current_timestamp(),
        "area": area,
        "complaint_text": cleaned_text,
        "issue_label": issue_prediction.label,
        "issue_confidence": issue_prediction.confidence,
        "priority_label": priority_prediction.label,
        "priority_score": priority_prediction.score,
        "repeated_reports": repeated_reports,
        "urgent_word_count": priority_prediction.urgent_word_count,
        "similar_area_issue_count": similar_area_issue_count,
        "has_image": 1 if has_image else 0,
        "image_filename": image_filename,
        "vision_label": vision_result.label if vision_result else None,
        "vision_confidence": vision_result.confidence if vision_result else None,
        "vision_severity": vision_result.severity_label if vision_result else None,
        "formal_report": formal_report,
    }
    insert_complaint(record)

    result = {
        "complaint_id": complaint_id,
        "submitted_at": record["submitted_at"],
        "issue_label": issue_prediction.label,
        "issue_confidence": issue_prediction.confidence,
        "vision_verified": issue_prediction.vision_verified,
        "matched_terms": issue_prediction.matched_terms,
        "priority_label": priority_prediction.label,
        "priority_score": priority_prediction.score,
        "priority_reasons": priority_prediction.reasons,
        "vision_description": vision_result.description if vision_result else None,
        "formal_report": formal_report,
        "area": area,
        "complaint_text": cleaned_text,
        "image_filename": image_filename,
    }
    return render_home(request, result=result)
