
from flask import Blueprint, request
from uuid import UUID

from api.extensions import db
from api.orm_models import ActionModel
from api.services.case_lifecycle import update_case_status
from api.errors import (
    NotActionOwnerError,
    InvalidActionError,
    VerifierIsOwnerError
)

actions_bp = Blueprint(
    "actions",
    __name__,
    url_prefix="/api/v1/actions"
)


@actions_bp.route("/<action_id>/complete", methods=["POST"])
def complete_action(action_id):

    # 1. Validate action ID
    try:
        action_uuid = UUID(action_id)
    except ValueError:
        return {
            "error": "invalid_action_id",
            "message": "Action ID must be a valid UUID."
        }, 422

    # 2. Validate request body
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise InvalidActionError("A valid JSON request body is required.")

    owner = data.get("owner")
    evidence_note = data.get("evidence_note")

    if not isinstance(owner, str) or not owner.strip():
        raise InvalidActionError("Owner is required.")

    if not isinstance(evidence_note, str) or not evidence_note.strip():
        raise InvalidActionError("Evidence note is required.")

    # 3. Find action
    action = db.session.get(ActionModel, str(action_uuid))

    if action is None:
        return {
            "error": "action_not_found",
            "message": "Action not found."
        }, 404

    # 4. Check ownership
    if action.owner != owner.strip():
        raise NotActionOwnerError(
            "Only the assigned owner can complete this action."
        )

    # 5. Check action status
    if action.status != "open":
        raise InvalidActionError(
            "Only open actions can be completed."
        )

    # 6. Update action and parent case atomically
    try:
        action.status = "complete"
        action.evidence_note = evidence_note.strip()

        update_case_status(action.case_id)

        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    # 7. Return response
    return {
        "action_id": str(action.action_id),
        "status": action.status
    }, 200


@actions_bp.route("/<action_id>/verify", methods=["POST"])
def verify_action(action_id):

    # 1. Validate action ID
    try:
        action_uuid = UUID(action_id)
    except ValueError:
        return {
            "error": "invalid_action_id",
            "message": "Action ID must be a valid UUID."
        }, 422

    # 2. Validate request body
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise InvalidActionError("A valid JSON request body is required.")

    verifier_id = data.get("verifier_id")

    if not isinstance(verifier_id, str) or not verifier_id.strip():
        raise InvalidActionError("Verifier ID is required.")

    verifier_id = verifier_id.strip()

    # 3. Find action
    action = db.session.get(ActionModel, str(action_uuid))

    if action is None:
        return {
            "error": "action_not_found",
            "message": "Action not found."
        }, 404

    # 4. Only completed actions can be verified
    if action.status != "complete":
        raise InvalidActionError(
            "Only completed actions can be verified."
        )

    # 5. Owner cannot verify their own action
    if action.owner == verifier_id:
        raise VerifierIsOwnerError(
            "Action owner cannot verify their own action."
        )

    # 6. Update verification details
    try:
        action.status = "verified"
        action.verified_by = verifier_id

        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    # 7. Return response
    return {
        "action_id": str(action.action_id),
        "status": action.status,
        "verified_by": action.verified_by
    }, 200
