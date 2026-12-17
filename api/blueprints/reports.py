from flask import Blueprint, request, jsonify
from api.services.report_service import ReportService
from intake.exceptions import ValidationError

reports_bp = Blueprint("reports", __name__)

report_service = ReportService()

@reports_bp.route("/reports", methods=["POST"])
def submit_report():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "A valid JSON object is required."
        }), 400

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
        return jsonify({
            "error": "missing_fields",
            "message": f"Missing fields: {', '.join(missing_fields)}"
        }), 400

    # Input type validation

    if not isinstance(data["event_at"], str):
        return jsonify({
            "error": "invalid_request",
            "message": "event_at must be a string."
        }), 400

    if not isinstance(data["unit_id"], str) or not data["unit_id"].strip():
        return jsonify({
            "error": "invalid_request",
            "message": "unit_id must be a non-empty string."
        }), 400

    if not isinstance(data["event_type"], str):
        return jsonify({
            "error": "invalid_request",
            "message": "event_type must be a string."
        }), 400

    if not isinstance(data["severity_estimate"], str):
        return jsonify({
            "error": "invalid_request",
            "message": "severity_estimate must be a string."
        }), 400

    if not isinstance(data["narrative"], str):
        return jsonify({
            "error": "invalid_request",
            "message": "narrative must be a string."
        }), 400

    if "high_alert_medicine_tag" in data and not isinstance(
        data["high_alert_medicine_tag"], bool
    ):
        return jsonify({
            "error": "invalid_request",
            "message": "high_alert_medicine_tag must be a Boolean."
        }), 400

    if "reporter_ref" in data and (
        not isinstance(data["reporter_ref"], str)
        or not data["reporter_ref"].strip()
    ):
        return jsonify({
            "error": "invalid_request",
            "message": "reporter_ref must be a non-empty string. Omit it for anonymous reporting."
        }), 400
    
    try:
        result = report_service.submit_report(data)

        return jsonify(result), 201

    except ValidationError as error:
        return jsonify({
            "error": "validation_error",
            "message": error.message,
        }), 422

    except (ValueError, TypeError, AttributeError) as error:
        return jsonify({
            "error": "invalid_request",
            "message": str(error),
        }), 400

    except Exception:
        return jsonify({
            "error": "internal_server_error",
            "message": "Unable to submit the report.",
        }), 500