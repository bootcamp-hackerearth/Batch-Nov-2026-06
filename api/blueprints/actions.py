from datetime import date
from uuid import UUID

from flask import Blueprint, request, jsonify
from api.extensions import db
from api.orm_models import ActionORM, CaseORM
from models.enums import ActionType, CaseStatus
from sqlalchemy.exc import SQLAlchemyError

from api.services.action_service import ActionService


actions_bp = Blueprint("actions", __name__)

action_service = ActionService()

@actions_bp.route("/cases/<case_id>/actions",methods=["POST"])
def add_action(case_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "A valid JSON object is required."
        }), 400

    required_fields = ["description", "owner", "due_date"]

    missing_fields = [
        field for field in required_fields
        if field not in data
    ]

    if missing_fields:
        return jsonify({
            "error": "missing_fields",
            "message": f"Missing fields: {', '.join(missing_fields)}"
        }), 400

    description = data["description"]
    owner = data["owner"]
    due_date_value = data["due_date"]

    if not isinstance(description, str) or not description.strip():
        return jsonify({
            "error": "invalid_description",
            "message": "Description must be a non-empty string."
        }), 400

    if not isinstance(owner, str) or not owner.strip():
        return jsonify({
            "error": "invalid_owner",
            "message": "Owner must be a non-empty string."
        }), 400

    if len(owner) > 100:
        return jsonify({
            "error": "invalid_owner",
            "message": "Owner cannot exceed 100 characters."
        }), 400

    try:
        due_date = date.fromisoformat(due_date_value)
    except (ValueError, TypeError):
        return jsonify({
            "error": "invalid_due_date",
            "message": "Due date must be in YYYY-MM-DD format."
        }), 400

    try:
        UUID(case_id)
    except ValueError:
        return jsonify({
            "error": "invalid_case_id",
            "message": "Invalid case ID format."
        }), 400

    action_type_value = data.get("action_type", "other")

    try:
        action_id = action_service.add_action(
            case_id=case_id,
            description=description,
            owner=owner,
            due_date=due_date,
            action_type_value=action_type_value,
        )

        return jsonify({
            "action_id": action_id
        }), 201

    except ValueError as error:
        message = str(error)

        if message == "Due date cannot be in the past.":
            return jsonify({
                "error": "invalid_due_date",
                "message": message,
            }), 422

        if message == "Invalid action type.":
            return jsonify({
                "error": "invalid_action_type",
                "message": message,
            }), 400

        raise

    except TypeError:
        return jsonify({
            "error": "invalid_action_type",
            "message": "Invalid action type."
        }), 400

    except LookupError as error:
        return jsonify({
            "error": "case_not_found",
            "message": str(error),
        }), 404

    except PermissionError as error:
        return jsonify({
            "error": "case_closed",
            "message": str(error),
        }), 409

    except SQLAlchemyError:
        return jsonify({
            "error": "action_creation_failed",
            "message": "Failed to create action."
        }), 500

@actions_bp.route("/actions/<action_id>/complete", methods=["POST"])
def complete_action(action_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "A valid JSON object is required."
        }), 400

    required_fields = ["owner", "evidence_note"]

    missing_fields = [
        field for field in required_fields
        if field not in data
    ]

    if missing_fields:
        return jsonify({
            "error": "missing_fields",
            "message": f"Missing fields: {', '.join(missing_fields)}"
        }), 400

    owner = data["owner"]
    evidence_note = data["evidence_note"]

    if not isinstance(owner, str) or not owner.strip():
        return jsonify({
            "error": "invalid_owner",
            "message": "Owner must be a non-empty string."
        }), 400

    if not isinstance(evidence_note, str) or not evidence_note.strip():
        return jsonify({
            "error": "invalid_evidence_note",
            "message": "Evidence note is required."
        }), 400

    try:
        UUID(action_id)
    except ValueError:
        return jsonify({
            "error": "invalid_action_id",
            "message": "Invalid action ID format."
        }), 400
    
    action = db.session.get(ActionORM, action_id)

    if action is None:
        return jsonify({
            "error": "action_not_found",
            "message": "Action not found."
        }), 404

    if action.owner != owner.strip():
        return jsonify({
            "error": "owner_permission_denied",
            "message": "Only the assigned owner can complete this action."
        }), 403
    
    if action.status != "open":
        return jsonify({
            "error": "invalid_action_status",
            "message": "Only open actions can be completed."
        }), 409

    try:
        case = db.session.get(CaseORM, action.case_id)
        
        if case is None:
            return jsonify({
                "error": "case_not_found",
                "message": "Associated case not found."
            }), 404
        
        action.status = "complete"
        action.evidence_note = evidence_note.strip()

        # case status updation
        case_actions = ActionORM.query.filter_by(
            case_id=action.case_id
        ).all()

        if all(
            item.status in ("complete", "verified")
            for item in case_actions
        ):
            case.status = "verifying"
        else:
            case.status = "actions_open"

        db.session.commit()

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({
            "error": "action_completion_failed",
            "message": "Failed to complete action."
        }), 500

    return jsonify({
        "status": action.status
    }), 200


@actions_bp.route("/actions/<action_id>/verify", methods=["POST"])
def verify_action(action_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "A valid JSON object is required."
        }), 400

    if "verifier_id" not in data:
        return jsonify({
            "error": "missing_fields",
            "message": "Missing fields: verifier_id"
        }), 400

    verifier_id = data["verifier_id"]

    if not isinstance(verifier_id, str) or not verifier_id.strip():
        return jsonify({
            "error": "invalid_verifier",
            "message": "Verifier ID must be a non-empty string."
        }), 400

    try:
        UUID(action_id)
    except ValueError:
        return jsonify({
            "error": "invalid_action_id",
            "message": "Invalid action ID format."
        }), 400

    action = db.session.get(ActionORM, action_id)

    if action is None:
        return jsonify({
            "error": "action_not_found",
            "message": "Action not found."
        }), 404

    if action.status != "complete":
        return jsonify({
            "error": "invalid_action_status",
            "message": "Only completed actions can be verified."
        }), 409

    if action.owner == verifier_id.strip():
        return jsonify({
            "error": "owner_permission_denied",
            "message": "Action owner cannot verify their own action."
        }), 403

    try:
        action.status = "verified"
        action.verified_by = verifier_id.strip()

        db.session.commit()

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({
            "error": "action_verification_failed",
            "message": "Failed to verify action."
        }), 500

    return jsonify({
        "status": action.status
    }), 200
