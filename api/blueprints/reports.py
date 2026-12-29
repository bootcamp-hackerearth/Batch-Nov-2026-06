from flask import Blueprint, request, jsonify
from api.services.report_service import ReportService
from api.errors import (
    InvalidRequestError,
    UnsupportedMediaTypeError,
)

reports_bp = Blueprint("reports", __name__)

report_service = ReportService()

@reports_bp.route("/reports", methods=["POST"])
def submit_report():

    # Check content type
    if not request.is_json:
        raise UnsupportedMediaTypeError(
            "Content-Type must be application/json."
        )

    # Parse JSON
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise InvalidRequestError(
            "A valid JSON object is required."
        )

    required_fields = [
        "event_at",
        "unit_id",
        "event_type",
        "severity_estimate",
        "narrative",
    ]

    missing_fields = [
        field for field in required_fields
        if field not in data
    ]

    if missing_fields:
        raise InvalidRequestError(
            f"Missing fields: {', '.join(missing_fields)}"
        )

    string_fields = [
        "event_at",
        "unit_id",
        "event_type",
        "severity_estimate",
        "narrative",
    ]

    for field in string_fields:
        if not isinstance(data[field], str):
            raise InvalidRequestError(
                f"{field} must be a string."
            )

    if not data["unit_id"].strip():
        raise InvalidRequestError(
            "unit_id cannot be empty."
        )

    if "high_alert_medicine_tag" in data and not isinstance(
        data["high_alert_medicine_tag"], bool
    ):
        raise InvalidRequestError(
            "high_alert_medicine_tag must be a Boolean."
        )

    if "reporter_ref" in data and (
        not isinstance(data["reporter_ref"], str)
        or not data["reporter_ref"].strip()
    ):
        raise InvalidRequestError(
            "reporter_ref must be a non-empty string. "
            "Omit it for anonymous reporting."
        )
    
    result = report_service.submit_report(data)

    return jsonify(result), 201