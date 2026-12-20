from flask import Blueprint, request, jsonify

from api.extensions import db
from api.orm_models import ActionRecord, CaseRecord
from models.enums import ActionStatus


actions_bp = Blueprint("actions", __name__, url_prefix="/api/v1")


# API 5: Complete an action
@actions_bp.route("/actions/<action_id>/complete", methods=["POST"])
def complete_action(action_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "validation_error",
            "message": "Request body must be a JSON object."
        }), 422

    owner = data.get("owner")
    evidence_note = data.get("evidence_note")

    if not isinstance(owner, str) or not owner.strip():
        return jsonify({
            "error": "validation_error",
            "message": "Owner is required."
        }), 422

    if not isinstance(evidence_note, str) or not evidence_note.strip():
        return jsonify({
            "error": "validation_error",
            "message": "Evidence note is required."
        }), 422

    # Find action
    action = db.session.get(ActionRecord, action_id)

    if action is None:
        return jsonify({
            "error": "not_found",
            "message": "Action not found."
        }), 404

    if action.owner != owner.strip():
        return jsonify({
            "error": "permission_denied",
            "message": "Only the assigned owner can complete this action."
        }), 403

    if action.status != ActionStatus.OPEN.value:
        return jsonify({
            "error": "validation_error",
            "message": "Only open actions can be completed."
        }), 422

    # Complete action
    action.status = ActionStatus.COMPLETE.value
    action.evidence_note = evidence_note.strip()

    # Update case status
    case = db.session.get(CaseRecord, action.case_id)

    if case and case.status != "closed":
        actions = ActionRecord.query.filter_by(
            case_id=action.case_id
        ).all()

        if all(
            item.status in (
                ActionStatus.COMPLETE.value,
                ActionStatus.VERIFIED.value
            )
            for item in actions
        ):
            case.status = "verifying"
        else:
            case.status = "actions_open"

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return jsonify({
        "message": "Action completed successfully.",
        "action_id": action.action_id,
        "case_id": action.case_id,
        "status": action.status,
        "evidence_note": action.evidence_note
    }), 200



# API 6: Verify an action
@actions_bp.route("/actions/<action_id>/verify", methods=["POST"])
def verify_action(action_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "validation_error",
            "message": "Request body must be a JSON object."
        }), 422

    verifier_id = data.get("verifier_id")

    if not isinstance(verifier_id, str) or not verifier_id.strip():
        return jsonify({
            "error": "validation_error",
            "message": "Verifier ID is required."
        }), 422

    # Find action
    action = db.session.get(ActionRecord, action_id)

    if action is None:
        return jsonify({
            "error": "not_found",
            "message": "Action not found."
        }), 404

    if action.status != ActionStatus.COMPLETE.value:
        return jsonify({
            "error": "validation_error",
            "message": "Only completed actions can be verified."
        }), 422

    if action.owner == verifier_id.strip():
        return jsonify({
            "error": "permission_denied",
            "message": "Action owner cannot verify their own action."
        }), 403

    # Verify action
    action.status = ActionStatus.VERIFIED.value
    action.verified_by = verifier_id.strip()

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return jsonify({
        "message": "Action verified successfully.",
        "action_id": action.action_id,
        "case_id": action.case_id,
        "status": action.status,
        "verified_by": action.verified_by
    }), 200
