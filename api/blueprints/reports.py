
from flask import Blueprint, request, jsonify
from services.report_service import ReportService
from intake.exceptions import ValidationError

reports_bp = Blueprint("reports", __name__, url_prefix="/api/v1")
report_service = ReportService()

@reports_bp.route("/reports", methods=["GET"])
def get_reports():
    reports = report_service.get_all_reports()
    return jsonify([
        {
            "report_id": report.report_id,
            "event_at": report.event_at.isoformat(),
            "unit_id": report.unit_id,
            "event_type": report.event_type,
            "severity_estimate": report.severity_estimate,
            "narrative": report.narrative,
            "submitted_at": (
                report.submitted_at.isoformat()
                if report.submitted_at else None
            ),
            "high_alert_medicine_tag": report.high_alert_medicine_tag
        }
        for report in reports
    ]), 200

@reports_bp.route("/reports", methods=["POST"])
def submit_report():
    data = request.get_json(silent=True)
    try:
        report, case = report_service.submit_report(data)
        return jsonify({
            "report_id": report.report_id,
            "case_id": case.case_id,
            "priority": case.priority
        }), 201
    except ValidationError as error:
        return jsonify({
            "error": "validation_error",
            "message": error.message
        }), 422
    except (ValueError, TypeError, KeyError) as error:
        return jsonify({
            "error": "validation_error",
            "message": str(error)
        }), 422
