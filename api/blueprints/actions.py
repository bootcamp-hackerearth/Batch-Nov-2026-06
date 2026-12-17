
from flask import Blueprint, request, jsonify

from api.services.action_api_service import ActionApiService
from exceptions import InvalidActionError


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
