
from flask import Blueprint, request, jsonify

from api.services.action_api_service import ActionApiService
from api.services.action_complete_service import ActionCompleteService
from api.services.action_verify_service import ActionVerifyService

actions_bp = Blueprint(
    "actions",
    __name__,
    url_prefix="/api/v1"
)


@actions_bp.route(
    "/cases/<case_id>/actions",
    methods=["POST"]
)
def add_action(case_id):

    # 1. Check whether request contains JSON
    if not request.is_json:
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be JSON."
        }), 400

    # 2. Read JSON data
    data = request.get_json()

    # 3. Check whether JSON is an object
    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be a JSON object."
        }), 400

    # 4. Call API service
    action = ActionApiService().add(case_id, data)

    # 5. Return created action ID
    return jsonify({
        "action_id": str(action.action_id)
    }), 201



@actions_bp.route("/actions/<action_id>/complete", methods=["POST"])
def complete_action(action_id):

    # 1. Identify who is making the request
    actor = request.headers.get("X-User-Id")

    if not actor or not actor.strip():
        return jsonify({
            "error": "missing_user",
            "message": "X-User-Id header is required."
        }), 400

    # 2. Check whether request contains JSON
    if not request.is_json:
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be JSON."
        }), 400

    data = request.get_json()

    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be a JSON object."
        }), 400

    # 3. Get evidence note
    evidence_note = data.get("evidence_note")

    # 4. Call service
    action = ActionCompleteService().complete(
        action_id,
        actor,
        evidence_note
    )

    # 5. Return response
    return jsonify({
        "status": action.status.value
    }), 200




@actions_bp.route("/actions/<action_id>/verify", methods=["POST"])
def verify_action(action_id):

    # 1. Check whether request body is JSON
    if not request.is_json:
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be JSON."
        }), 400

    # 2. Read JSON data
    data = request.get_json()

    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be a JSON object."
        }), 400

    # 3. Get verifier ID
    verifier_id = data.get("verifier_id")

    # 4. Call service
    action = ActionVerifyService().verify(
        action_id,
        verifier_id
    )

    # 5. Return response
    return jsonify({
        "status": action.status.value
    }), 200