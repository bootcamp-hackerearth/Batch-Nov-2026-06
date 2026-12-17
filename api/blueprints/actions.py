from flask import Blueprint, request, jsonify
from datetime import date

from api.extensions import db
from api.orm_models import Action, Case
from models.enums import ActionType, ActionStatus, CaseStatus
from sqlalchemy import select

action_bp = Blueprint(
    "actions",
    __name__,
    url_prefix="/api/v1"
)

@action_bp.route("/cases/<case_id>/actions", methods=["POST"])
def add_action(case_id):

    case = db.session.get(Case, case_id)

    if case is None:
        return jsonify({
            "error": "case_not_found",
            "message": "Case not found."
        }), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be a valid JSON object."
        }), 422

    required_fields = ["description", "owner", "due_date", "type"]

    missing_fields = [
        field for field in required_fields
        if field not in data
    ]

    if missing_fields:
        return jsonify({
            "error": "missing_fields",
            "message": f"Missing required fields: {', '.join(missing_fields)}"
        }), 422

    for field in ("description", "owner"):
        if not isinstance(data[field], str) or not data[field].strip():
            return jsonify({
                "error": "invalid_field",
                "message": f"{field} must be a non-empty string."
            }), 422
        
    if not isinstance(data["due_date"], str) or not data["due_date"].strip():
        return jsonify({
            "error": "invalid_due_date",
            "message": "due_date must be a non-empty string in YYYY-MM-DD format."
        }), 422

    try:
        due_date = date.fromisoformat(data["due_date"])
    except (ValueError, TypeError):
        return jsonify({
            "error": "invalid_due_date",
            "message": "due_date must be in YYYY-MM-DD format."
        }), 422

    if due_date < date.today():
        return jsonify({
            "error": "invalid_due_date",
            "message": "due_date cannot be in the past."
        }), 422

    action_type = data["type"]

    if not isinstance(action_type, str) or action_type not in [
        item.value for item in ActionType
    ]:
        return jsonify({
            "error": "invalid_action_type",
            "message": "Invalid action type."
        }), 422

    try:
        if case.status not in (CaseStatus.INVESTIGATING, CaseStatus.ACTIONS_OPEN):
            return jsonify({
                "error": "invalid_case_status",
                "message": "Actions can only be added to cases that are investigating or have actions open."
            }), 409
        action = Action(
            case_id=case.case_id,
            description=data["description"].strip(),
            owner=data["owner"].strip(),
            due_date=due_date,
            action_type=ActionType(action_type)
        )
        db.session.add(action)
        case.status = CaseStatus.ACTIONS_OPEN

        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return jsonify({
        "action_id": str(action.action_id)
    }), 201



@action_bp.route("/actions/<action_id>/complete", methods=["PATCH"])
def complete_action(action_id):

    action = db.session.get(Action, action_id)

    if action is None:
        return jsonify({
            "error": "action_not_found",
            "message": "Action not found."
        }), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be a valid JSON object."
        }), 422

    required_fields = ["owner", "evidence_note"]

    missing_fields = [
        field for field in required_fields
        if field not in data
    ]

    if missing_fields:
        return jsonify({
            "error": "missing_fields",
            "message": f"Missing required fields: {', '.join(missing_fields)}"
        }), 422

    for field in ("owner", "evidence_note"):
        if not isinstance(data[field], str) or not data[field].strip():
            return jsonify({
                "error": "invalid_field",
                "message": f"{field} must be a non-empty string."
            }), 422

    if data["owner"].strip() != action.owner:
        return jsonify({
            "error": "unauthorized",
            "message": "Only the assigned owner can complete this action."
        }), 403

    try:
        action.evidence_note = data["evidence_note"].strip()
        action.status = ActionStatus.COMPLETE

        # Get all actions belonging to this case
        stmt = select(Action).where(
            Action.case_id == action.case_id
        )
        actions = db.session.execute(stmt).scalars().all()

         # Check whether all actions are complete
        all_completed = all(
            item.status == ActionStatus.COMPLETE
            for item in actions
        )

        if all_completed:
            case = db.session.get(Case, action.case_id)
            case.status = CaseStatus.VERIFYING

        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return jsonify({
        "status": action.status.value
    }), 200



@action_bp.route("/actions/<action_id>/verify", methods=["PATCH"])
def verify_action(action_id):

    action = db.session.get(Action, action_id)

    if action is None:
        return jsonify({
            "error": "action_not_found",
            "message": "Action not found."
        }), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be a valid JSON object."
        }), 422

    if "verifier_id" not in data:
        return jsonify({
            "error": "missing_fields",
            "message": "Missing required field: verifier_id"
        }), 422

    verifier_id = data["verifier_id"]

    if not isinstance(verifier_id, str) or not verifier_id.strip():
        return jsonify({
            "error": "invalid_field",
            "message": "verifier_id must be a non-empty string."
        }), 422

    if verifier_id.strip() == action.owner:
        return jsonify({
            "error": "unauthorized",
            "message": "The action owner cannot verify their own action."
        }), 403

    if action.status != ActionStatus.COMPLETE:
        return jsonify({
            "error": "action_not_complete",
            "message": "Only completed actions can be verified."
        }), 422

    case = db.session.get(Case, action.case_id)

    if case.status != CaseStatus.VERIFYING:
        return jsonify({
            "error": "case_not_ready_for_verification",
            "message": "The case must be in verifying status."
        }), 422

    try:
        action.status = ActionStatus.VERIFIED
        action.verified_by = verifier_id.strip()
        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return jsonify({
        "status": action.status.value
    }), 200