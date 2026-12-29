from datetime import date
from uuid import UUID

from flask import Blueprint, request, jsonify
from api.errors import (
    InvalidRequestError,
    UnsupportedMediaTypeError,
)

from api.services.action_service import ActionService


actions_bp = Blueprint("actions", __name__)

action_service = ActionService()

@actions_bp.route("/cases/<case_id>/actions",methods=["POST"])
def add_action(case_id):

    if not request.is_json:
        raise UnsupportedMediaTypeError(
            "Content-Type must be application/json."
        )
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise InvalidRequestError(
            "A valid JSON object is required."
        )

    required_fields = ["description", "owner", "due_date"]

    missing_fields = [
        field for field in required_fields
        if field not in data
    ]

    if missing_fields:
        raise InvalidRequestError(
            f"Missing fields: {', '.join(missing_fields)}"
        )

    description = data["description"]
    owner = data["owner"]
    due_date_value = data["due_date"]

    if not isinstance(description, str) or not description.strip():
        raise InvalidRequestError(
            "Description must be a non-empty string."
        )

    if not isinstance(owner, str) or not owner.strip():
        raise InvalidRequestError(
            "Owner must be a non-empty string."
        )

    if not isinstance(due_date_value, str):
        raise InvalidRequestError(
            "Due date must be in YYYY-MM-DD format."
        )

    try:
        due_date = date.fromisoformat(due_date_value)
    except ValueError:
        raise InvalidRequestError(
            "Due date must be in YYYY-MM-DD format."
        ) from None

    try:
        UUID(case_id)
    except ValueError:
        raise InvalidRequestError("Invalid case ID format.") from None

    action_type_value = data.get("action_type", "other")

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


@actions_bp.route("/actions/<action_id>/complete", methods=["POST"])
def complete_action(action_id):

    if not request.is_json:
        raise UnsupportedMediaTypeError(
            "Content-Type must be application/json."
        )
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise InvalidRequestError(
            "A valid JSON object is required."
        )

    required_fields = ["owner", "evidence_note"]

    missing_fields = [
        field for field in required_fields
        if field not in data
    ]

    if missing_fields:
        raise InvalidRequestError(
            f"Missing fields: {', '.join(missing_fields)}"
        )

    owner = data["owner"]
    evidence_note = data["evidence_note"]

    if not isinstance(owner, str) or not owner.strip():
        raise InvalidRequestError(
            "Owner must be a non-empty string."
        )

    if not isinstance(evidence_note, str) or not evidence_note.strip():
        raise InvalidRequestError(
            "Evidence note is required."
        )

    try:
        UUID(action_id)
    except ValueError:
        raise InvalidRequestError("Invalid action ID format.") from None

    status = action_service.complete_action(
        action_id=action_id,
        owner=owner,
        evidence_note=evidence_note,
    )

    return jsonify({"status": status}), 200


@actions_bp.route("/actions/<action_id>/verify", methods=["POST"])
def verify_action(action_id):

    if not request.is_json:
        raise UnsupportedMediaTypeError(
            "Content-Type must be application/json."
        )
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise InvalidRequestError(
            "A valid JSON object is required."
        )

    if "verifier_id" not in data:
        raise InvalidRequestError(
            "Missing fields: verifier_id"
        )

    verifier_id = data["verifier_id"]

    if not isinstance(verifier_id, str) or not verifier_id.strip():
        raise InvalidRequestError(
            "Verifier ID must be a non-empty string."
        )

    try:
        UUID(action_id)
    except ValueError:
        raise InvalidRequestError("Invalid action ID format.") from None

    status = action_service.verify_action(
        action_id,
        verifier_id
    )

    return jsonify({
        "status": status
    }), 200