from flask import Blueprint, request, jsonify
from datetime import date

from api.extensions import db
from api.orm_models import Action, Case
from models.enums import ActionType

action_bp = Blueprint(
    "actions",
    __name__,
    url_prefix="/api/v1/cases"
)

@action_bp.route("/<case_id>/actions", methods=["POST"])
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
        action = Action(
            case_id=case.case_id,
            description=data["description"].strip(),
            owner=data["owner"].strip(),
            due_date=due_date,
            action_type=ActionType(action_type)
        )
        db.session.add(action)
        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return jsonify({
        "action_id": str(action.action_id)
    }), 201
