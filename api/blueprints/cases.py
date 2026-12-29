from flask import Blueprint, request, jsonify
from api.services.case_service import CaseService
from uuid import UUID
from api.errors import InvalidRequestError, UnsupportedMediaTypeError

cases_bp = Blueprint("cases", __name__)

case_service = CaseService()

@cases_bp.route("/cases", methods=["GET"])
def get_cases():
    status = request.args.get("status")
    priority = request.args.get("priority")

    cases = case_service.get_cases(
        status=status,
        priority=priority,
    )

    return jsonify(cases), 200


@cases_bp.route("/cases/<case_id>/investigation", methods=["PATCH"])
def update_investigation(case_id):

    if not request.is_json:
        raise UnsupportedMediaTypeError(
            "Content-Type must be application/json."
        )

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise InvalidRequestError(
            "A valid JSON object is required."
        )

    category = data.get("category")
    detail = data.get("detail")

    try:
        UUID(case_id)
    except ValueError:
        raise InvalidRequestError("Invalid case ID format.")

    status = case_service.update_investigation(
        case_id=case_id,
        category=category,
        detail=detail,
    )

    return jsonify({"status": status}), 200


@cases_bp.route("/cases/<case_id>/close", methods=["POST"])
def close_case(case_id):

    if not request.is_json:
        raise UnsupportedMediaTypeError(
            "Content-Type must be application/json."
        )

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise InvalidRequestError(
            "A valid JSON object is required."
        )

    closing_note = data.get("closing_note")

    try:
        UUID(case_id)
    except ValueError:
        raise InvalidRequestError("Invalid case ID format.")

    status = case_service.close_case(
        case_id,
        closing_note,
    )

    return jsonify({"status": status}), 200