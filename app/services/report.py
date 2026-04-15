from __future__ import annotations


def build_formal_report(
    complaint_id: str,
    area: str,
    issue_label: str,
    priority_label: str,
    complaint_text: str,
    repeated_reports: int,
    has_image: bool,
    similar_area_issue_count: int,
    vision_description: str | None = None,
) -> str:
    evidence_text = "Image evidence has been attached." if has_image else "No image evidence has been attached."
    
    vision_text = ""
    if vision_description:
        vision_text = f" Integrated Vision AI analysis: {vision_description}"

    similar_text = (
        f" The system found {similar_area_issue_count} similar complaint(s) in the same area."
        if similar_area_issue_count > 0
        else ""
    )

    return (
        f"Complaint {complaint_id} has been registered for {area}. "
        f"The issue has been categorized as '{issue_label}' with a predicted priority of '{priority_label}'. "
        f"{vision_text} "
        f"Citizen statement: {complaint_text} "
        f"Repeated report count provided by the user: {repeated_reports}. "
        f"{evidence_text}{similar_text} "
        f"Recommended action: assign the matter to the concerned municipal team, verify the site, "
        f"and initiate corrective action according to the indicated priority level."
    )
