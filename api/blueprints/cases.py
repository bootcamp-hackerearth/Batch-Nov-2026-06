from datetime import date, datetime, timezone
from uuid import uuid4

from flask import Blueprint, request, jsonify

from api.extensions import db
from api.orm_models import CaseRecord, ActionRecord
from models.enums import ActionStatus, ActionType

cases_bp = Blueprint("cases", __name__, url_prefix="/api/v1")


# API 2: Get and filter cases
@cases_bp.route("/cases", methods=["GET"])
def get_cases():

    query = CaseRecord.query

    status = request.args.get("status")
    priority = request.args.get("priority")

    if status:
        query = query.filter_by(status=status)

    if priority:
        query = query.filter_by(priority=priority)

    cases = query.all()

    return jsonify([
        {
            "case_id": case.case_id,
            "report_id": case.report_id,
            "severity": case.severity,
            "priority": case.priority,
            "status": case.status,
            "opened_at": (
                case.opened_at.isoformat()
                if case.opened_at else None
            )
        }
        for case in cases
    ]), 200


# API 3: Update case investigation
@cases_bp.route("/cases/<case_id>/investigation", methods=["POST"])
def update_investigation(case_id):

    data = request.get_json(silent=True)

    # Validate request body
    if not isinstance(data, dict):
        return jsonify({
            "error": "validation_error",
            "message": "Request body must be a JSON object."
        }), 422

    category = data.get("category")
    detail = data.get("detail")

    # Check valid root cause category
    valid_categories = ("people", "process", "equipment", "environment")

    if category not in valid_categories:
        return jsonify({
            "error": "validation_error",
            "message": "Invalid root cause category."
        }), 422

    if not isinstance(detail, str) or not detail.strip():
        return jsonify({
            "error": "validation_error",
            "message": "Investigation detail must be a non-empty string."
        }), 422

    # Find case in database
    case = db.session.get(CaseRecord, case_id)

    if case is None:
        return jsonify({
            "error": "not_found",
            "message": "Investigation case not found."
        }), 404

    # Update root cause
    case.root_cause = {
        **case.root_cause,
        category: detail.strip()
}

    # Move case to investigating
    if case.status == "open":
        case.status = "investigating"

    # Save changes
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return jsonify({
        "message": "Investigation updated successfully.",
        "case_id": case.case_id,
        "root_cause": case.root_cause,
        "status": case.status
    }), 200



# API 4: Create a corrective action
@cases_bp.route("/cases/<case_id>/actions", methods=["POST"])
def create_action(case_id):

    data = request.get_json(silent=True)

    # Validate request body
    if not isinstance(data, dict):
        return jsonify({
            "error": "validation_error",
            "message": "Request body must be a JSON object."
        }), 422

    description = data.get("description")
    owner = data.get("owner")
    due_date_value = data.get("due_date")
    action_type_value = data.get("action_type", "other")

    if not isinstance(description, str) or not description.strip():
        return jsonify({
            "error": "validation_error",
            "message": "Description is required."
        }), 422

    if not isinstance(owner, str) or not owner.strip():
        return jsonify({
            "error": "validation_error",
            "message": "Owner is required."
        }), 422

    # Validate due date
    try:
        due_date = date.fromisoformat(due_date_value)
    except (ValueError, TypeError):
        return jsonify({
            "error": "validation_error",
            "message": "Due date must use YYYY-MM-DD format."
        }), 422

    if due_date < date.today():
        return jsonify({
            "error": "validation_error",
            "message": "Due date cannot be in the past."
        }), 422

    # Validate action type
    try:
        action_type = ActionType(action_type_value)
    except (ValueError, TypeError):
        return jsonify({
            "error": "validation_error",
            "message": "Invalid action type."
        }), 422

    # Find the case
    case = db.session.get(CaseRecord, case_id)

    if case is None:
        return jsonify({
            "error": "not_found",
            "message": "Case not found."
        }), 404

    if case.status == "closed":
        return jsonify({
            "error": "validation_error",
            "message": "Cannot add actions to a closed case."
        }), 422

    # Create and save action
    action = ActionRecord(
        action_id=str(uuid4()),
        case_id=case_id,
        description=description.strip(),
        owner=owner.strip(),
        due_date=due_date,
        action_type=action_type.value,
        status=ActionStatus.OPEN.value
    )

    case.status = "actions_open"

    try:
        db.session.add(action)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return jsonify({
        "action_id": action.action_id,
        "case_id": action.case_id,
        "description": action.description,
        "owner": action.owner,
        "due_date": action.due_date.isoformat(),
        "action_type": action.action_type,
        "status": action.status
    }), 201



# API 7: Close a case
@cases_bp.route("/cases/<case_id>/close", methods=["POST"])
def close_case(case_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "validation_error",
            "message": "Request body must be a JSON object."
        }), 422

    closing_note = data.get("closing_note")

    if not isinstance(closing_note, str) or not closing_note.strip():
        return jsonify({
            "error": "validation_error",
            "message": "Closing note cannot be blank."
        }), 422

    # Find case
    case = db.session.get(CaseRecord, case_id)

    if case is None:
        return jsonify({
            "error": "not_found",
            "message": "Case not found."
        }), 404

    if case.status == "closed":
        return jsonify({
            "error": "validation_error",
            "message": "Case is already closed."
        }), 422

    if case.status != "verifying":
        return jsonify({
            "error": "validation_error",
            "message": "Case must be in verifying status."
        }), 422

    # Check all actions
    actions = ActionRecord.query.filter_by(
        case_id=case_id
    ).all()

    if not actions:
        return jsonify({
            "error": "validation_error",
            "message": "Case must have at least one action."
        }), 422

    if any(action.status != ActionStatus.VERIFIED.value for action in actions):
        return jsonify({
            "error": "validation_error",
            "message": "All actions must be verified."
        }), 422

    # Close case
    case.closing_note = closing_note.strip()
    case.closed_at = datetime.now(timezone.utc)
    case.status = "closed"

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return jsonify({
        "message": "Case closed successfully.",
        "case_id": case.case_id,
        "status": case.status,
        "closing_note": case.closing_note,
        "closed_at": case.closed_at.isoformat()
    }), 200
