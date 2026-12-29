from flask import Blueprint, request, jsonify

from services.action_service import ActionService


actions_bp = Blueprint("actions", __name__, url_prefix="/api/v1")

action_service = ActionService()


# API: Get all actions
@actions_bp.route("/actions", methods=["GET"])
def get_actions():

    case_id = request.args.get("case_id")
    status = request.args.get("status")

    actions = action_service.get_actions(case_id, status)

    return jsonify([
        {
            "action_id": action.action_id,
            "case_id": action.case_id,
            "description": action.description,
            "owner": action.owner,
            "due_date": action.due_date.isoformat(),
            "status": action.status,
            "action_type": action.action_type,
            "evidence_note": action.evidence_note,
            "verified_by": action.verified_by
        }
        for action in actions
    ]), 200


# API 5: Complete an action
@actions_bp.route("/actions/<action_id>/complete", methods=["POST"])
def complete_action(action_id):

    data = request.get_json(silent=True)

    try:

        action = action_service.complete_action(action_id, data)

        return jsonify({
            "message": "Action completed successfully.",
            "action_id": action.action_id,
            "case_id": action.case_id,
            "status": action.status,
            "evidence_note": action.evidence_note
        }), 200

    except ValueError as error:

        return jsonify({
            "error": "validation_error",
            "message": str(error)
        }), 422

    except LookupError as error:

        return jsonify({
            "error": "not_found",
            "message": str(error)
        }), 404

    except PermissionError as error:

        return jsonify({
            "error": "permission_denied",
            "message": str(error)
        }), 403


# API 6: Verify an action
@actions_bp.route("/actions/<action_id>/verify", methods=["POST"])
def verify_action(action_id):

    data = request.get_json(silent=True)

    try:

        action = action_service.verify_action(action_id, data)

        return jsonify({
            "message": "Action verified successfully.",
            "action_id": action.action_id,
            "case_id": action.case_id,
            "status": action.status,
            "verified_by": action.verified_by
        }), 200

    except ValueError as error:

        return jsonify({
            "error": "validation_error",
            "message": str(error)
        }), 422

    except LookupError as error:

        return jsonify({
            "error": "not_found",
            "message": str(error)
        }), 404

    except PermissionError as error:

        return jsonify({
            "error": "permission_denied",
            "message": str(error)
        }), 403

    