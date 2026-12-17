from flask import Blueprint, request, jsonify
from datetime import datetime, timezone
from models import CaseStatus, Priority, ActionStatus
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


@case_bp.route("/<case_id>/investigation", methods=["PATCH"])
def save_investigation(case_id):

    case = db.session.get(Case, case_id)

    if case is None:
        return jsonify({
            "error": "case_not_found",
            "message": "Case not found."
        }), 404
        # HTTP 404 Not Found means the requested resource doesn't exist.
    
    if case.status == CaseStatus.CLOSED:
        return jsonify({
            "error": "case_not_updatable",
            "message": "Cannot update investigation for a closed case."
        }), 409
        # 409 Conflict means the request conflicts with the current state of the resource.

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be a valid JSON object."
        }), 422

    root_cause = data.get("root_cause")

    if not isinstance(root_cause, dict):
        return jsonify({
            "error": "invalid_root_cause",
            "message": "root_cause must be a JSON object."
        }), 422

    if not root_cause:
        return jsonify({
            "error": "empty_root_cause",
            "message": "At least one root-cause category must be provided."
        }), 422

    allowed_categories = {
        "people",
        "process",
        "equipment",
        "environment"
    }

    invalid_categories = set(root_cause.keys()) - allowed_categories

    if invalid_categories:
        return jsonify({
            "error": "invalid_root_cause_category",
            "message": f"Invalid categories: {', '.join(invalid_categories)}"
        }), 422    

    for category, value in root_cause.items():
        if not isinstance(value, str) or not value.strip():
            return jsonify({
                "error": "invalid_root_cause_value",
                "message": f"{category} must be a non-empty string."
            }), 422

    try:
        updated_root_cause = case.root_cause.copy()
        updated_root_cause.update(root_cause)

        case.root_cause = updated_root_cause
        case.status = CaseStatus.INVESTIGATING

        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return jsonify({
        "message": "Investigation saved successfully.",
        "case_id": str(case.case_id),
        "status": case.status.value,
        "root_cause": case.root_cause
    }), 200


@case_bp.route("/<case_id>/close", methods=["PATCH"])
def close_case(case_id):

    case = db.session.get(Case, case_id)

    if case is None:
        return jsonify({
            "error": "case_not_found",
            "message": "Case not found."
        }), 404

    if case.status == CaseStatus.CLOSED:
        return jsonify({
            "error": "case_already_closed",
            "message": "This case is already closed."
        }), 409

    if case.status != CaseStatus.VERIFYING:
        return jsonify({
            "error": "case_not_ready_to_close",
            "message": "Case must be in verifying status before closing."
        }), 409

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be a valid JSON object."
        }), 422

    closing_note = data.get("closing_note")

    if not isinstance(closing_note, str) or not closing_note.strip():
        return jsonify({
            "error": "invalid_closing_note",
            "message": "closing_note must be a non-empty string."
        }), 422

    # Check whether all actions are verified
    all_verified = all(
        action.status == ActionStatus.VERIFIED
        for action in case.actions
    )

    if not case.actions or not all_verified:
        return jsonify({
            "error": "action_not_verified",
            "message": "All actions must be verified before closing the case."
        }), 422

    try:
        case.closing_note = closing_note.strip()
        case.status = CaseStatus.CLOSED
        case.closed_at = datetime.now(timezone.utc)

        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return jsonify({
        "status": case.status.value
    }), 200