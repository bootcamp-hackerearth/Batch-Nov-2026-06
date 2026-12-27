from flask import Blueprint, request, jsonify

from api.schemas.action_schema import (
    validate_add_action_payload,
    validate_complete_action_payload,
    validate_verify_action_payload,
    ActionRequestValidationError
)

from api.services.action_service import ActionService


action_bp = Blueprint(
    "actions",
    __name__,
    url_prefix="/api/v1"
)

action_service = ActionService()


# 1. POST /api/v1/cases/<case_id>/actions
@action_bp.route("/cases/<case_id>/actions", methods=["POST"])
def add_action(case_id):

    data = request.get_json(silent=True)

    try:
        validated_data = validate_add_action_payload(data)

    except ActionRequestValidationError as error:
        return jsonify({
            "error": error.error,
            "message": error.message
        }), 422

    try:
        result = action_service.add_action(
            case_id,
            validated_data
        )

    except ValueError as error:

        error_messages = {
            "case_not_found": (
                "case_not_found",
                "Case not found.",
                404
            ),
            "invalid_case_status": (
                "invalid_case_status",
                "Actions can only be added to cases that are investigating or have actions open.",
                409
            )
        }

        error_code = str(error)

        if error_code not in error_messages:
            raise

        code, message, status_code = error_messages[error_code]

        return jsonify({
            "error": code,
            "message": message
        }), status_code

    return jsonify(result), 201


# 2. POST /api/v1/actions/<action_id>/complete
@action_bp.route("/actions/<action_id>/complete", methods=["POST"])
def complete_action(action_id):

    data = request.get_json(silent=True)

    try:
        validated_data = validate_complete_action_payload(data)

    except ActionRequestValidationError as error:
        return jsonify({
            "error": error.error,
            "message": error.message
        }), 422

    # Get caller identity from HTTP header
    header_owner = request.headers.get("X-User-Id")

    if not header_owner or not header_owner.strip():
        return jsonify({
            "error": "missing_user_identity",
            "message": "X-User-Id header is required."
        }), 401

    header_owner = header_owner.strip()
    body_owner = validated_data["owner"]

    # Ensure both identities match
    if header_owner != body_owner:
        return jsonify({
            "error": "identity_mismatch",
            "message": "X-User-Id must match the owner in the request body."
        }), 403

    try:
        result = action_service.complete_action(
            action_id,
            validated_data["owner"],
            validated_data["evidence_note"]
        )

    except ValueError as error:

        error_messages = {
            "action_not_found": (
                "action_not_found",
                "Action not found.",
                404
            ),
            "unauthorized": (
                "unauthorized",
                "Only the assigned owner can complete this action.",
                403
            ),
            "action_not_open": (
                "action_not_open",
                "Only open actions can be completed.",
                409
            ),
        }

        error_code = str(error)

        if error_code not in error_messages:
            raise

        code, message, status_code = error_messages[error_code]

        return jsonify({
            "error": code,
            "message": message
        }), status_code

    return jsonify(result), 200


# 3. POST /api/v1/actions/<action_id>/verify
@action_bp.route("/actions/<action_id>/verify", methods=["POST"])
def verify_action(action_id):

    data = request.get_json(silent=True)

    try:
        validated_data = validate_verify_action_payload(data)

    except ActionRequestValidationError as error:
        return jsonify({
            "error": error.error,
            "message": error.message
        }), 422

    try:
        result = action_service.verify_action(
            action_id,
            validated_data["verifier_id"]
        )

    except ValueError as error:

        error_messages = {
            "action_not_found": (
                "action_not_found",
                "Action not found.",
                404
            ),
            "unauthorized": (
                "unauthorized",
                "The action owner cannot verify their own action.",
                403
            ),
            "action_not_complete": (
                "action_not_complete",
                "Only completed actions can be verified.",
                422
            ),
            "case_not_ready_for_verification": (
                "case_not_ready_for_verification",
                "The case must be in verifying status.",
                422
            )
        }

        error_code = str(error)

        if error_code not in error_messages:
            raise

        code, message, status_code = error_messages[error_code]

        return jsonify({
            "error": code,
            "message": message
        }), status_code

    return jsonify(result), 200
