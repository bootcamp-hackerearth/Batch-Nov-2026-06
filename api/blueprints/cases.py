from flask import Blueprint, request, jsonify

from api.schemas.case_schema import (
    validate_case_filters,
    validate_investigation_payload,
    validate_close_payload,
    CaseRequestValidationError
)

from api.services.case_service import CaseService


case_bp = Blueprint(
    "cases",
    __name__,
    url_prefix="/api/v1/cases"
)

case_service = CaseService()


# GET /api/v1/cases
@case_bp.route("", methods=["GET"])
def get_cases():

    status = request.args.get("status")
    priority = request.args.get("priority")

    try:
        validate_case_filters(status, priority)

    except CaseRequestValidationError as error:
        return jsonify({
            "error": error.error,
            "message": error.message
        }), 422

    result = case_service.get_cases(
        status=status,
        priority=priority
    )

    return jsonify(result), 200


# POST /api/v1/cases/<case_id>/investigation
@case_bp.route("/<case_id>/investigation", methods=["POST"])
def save_investigation(case_id):

    data = request.get_json(silent=True)

    try:
        validated_data = validate_investigation_payload(data)

    except CaseRequestValidationError as error:
        return jsonify({
            "error": error.error,
            "message": error.message
        }), 422

    try:
        result = case_service.save_investigation(
            case_id,
            validated_data["root_cause"]
        )

    except ValueError as error:

        error_messages = {
            "case_not_found": (
                "case_not_found",
                "Case not found.",
                404
            ),
            "case_not_updatable": (
                "case_not_updatable",
                "Cannot update investigation for a closed case.",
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

    return jsonify(result), 200


# POST /api/v1/cases/<case_id>/close
@case_bp.route("/<case_id>/close", methods=["POST"])
def close_case(case_id):

    data = request.get_json(silent=True)

    try:
        validated_data = validate_close_payload(data)

    except CaseRequestValidationError as error:
        return jsonify({
            "error": error.error,
            "message": error.message
        }), 422

    try:
        result = case_service.close_case(
            case_id,
            validated_data["closing_note"]
        )

    except ValueError as error:

        error_messages = {
            "case_not_found": (
                "case_not_found",
                "Case not found.",
                404
            ),
            "case_already_closed": (
                "case_already_closed",
                "This case is already closed.",
                409
            ),
            "case_not_ready_to_close": (
                "case_not_ready_to_close",
                "Case must be in verifying status before closing.",
                409
            ),
            "action_not_verified": (
                "action_not_verified",
                "All actions must be verified before closing the case.",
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
