from flask import Blueprint, request, jsonify

from api.schemas.report_schema import (
    validate_report_payload,
    ReportRequestValidationError
)

from api.services.report_service import ReportService


report_bp = Blueprint(
    "report_submission",
    __name__,
    url_prefix="/api/v1/reports"
)

report_service = ReportService()


@report_bp.route("", methods=["POST"])
def submit_report():

    if not request.is_json:
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be JSON."
        }), 400
    
    data = request.get_json(silent=True)

    # 1. Validate incoming request
    try:
        validated_data = validate_report_payload(data)

    except ReportRequestValidationError as error:
        return jsonify({
            "error": error.error,
            "message": error.message
        }), 422

    # 2. Execute business logic
    result = report_service.submit_report(validated_data)

    # 3. Return HTTP response
    return jsonify(result), 201
