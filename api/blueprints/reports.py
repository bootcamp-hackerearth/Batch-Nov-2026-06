
from datetime import datetime, timezone

from flask import Blueprint, request, jsonify, current_app

from intake.validation import ReportValidator
from api.services.report_intake import ReportIntake
from api.services.triage_service import TriageService
from api.services.case_service import CaseService
from api.repositories.report_repository import ReportPersistence


reports_bp = Blueprint("reports", __name__, url_prefix="/api/v1")


@reports_bp.route("/reports", methods=["POST"])
def create_report():

    if not request.is_json:
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be JSON."
        }), 400

    data = request.get_json()

    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "JSON body must be an object."
        }), 400

    patient_names = current_app.config["PATIENT_NAMES"]

    validator = ReportValidator(patient_names)
    intake = ReportIntake(validator)

    now = datetime.now(timezone.utc)

    # 1. Validate input and create report
    report, identity = intake.submit(data, now)

    # 2. Determine severity and priority
    triage_service = TriageService()
    severity, priority = triage_service.triage_report(report)

    # 3. Create case and notifications
    case_service = CaseService()
    case, notifications = case_service.open_case(
        report,
        severity,
        priority
    )

    # 4. Save everything in MySQL
    persistence = ReportPersistence()

    persistence.save_report_bundle(
        report,
        case,
        notifications,
        identity
    )

    # 5. Return success response
    return jsonify({
        "report_id": str(report.report_id),
        "case_id": str(case.case_id),
        "priority": priority.value
    }), 201
