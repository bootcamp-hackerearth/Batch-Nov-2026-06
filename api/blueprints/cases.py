from flask import Blueprint, request, jsonify
from datetime import datetime, timezone
from models import CaseStatus, Priority
from api.orm_models import Case
from api.extensions import db

case_bp = Blueprint(
    "cases",
    __name__,
    url_prefix="/api/v1/cases"
)

@case_bp.route("", methods=["GET"])
def get_cases():

    status = request.args.get("status")
    priority = request.args.get("priority")

    if status and status not in [item.value for item in CaseStatus]:
        return jsonify({
            "error": "invalid_status",
            "message": "Invalid case status."
        }), 422

    if priority and priority not in [item.value for item in Priority]:
        return jsonify({
            "error": "invalid_priority",
            "message": "Invalid case priority."
        }), 422

    query = db.select(Case)

    if status:
        query = query.where(Case.status == status)

    if priority:
        query = query.where(Case.priority == priority)

    cases = db.session.execute(query).scalars().all()

    now = datetime.now(timezone.utc)
    
    case_list = []

    for case in cases:
        age_days = (
            now - case.opened_at.replace(tzinfo=timezone.utc)
        ).days
        
        case_list.append({
            "case_id": str(case.case_id),
            "severity": case.severity.value,
            "status": case.status.value,
            "age_days": age_days
        })

    return jsonify(case_list), 200
