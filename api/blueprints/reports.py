
from datetime import datetime, timedelta, timezone

from flask import Blueprint, request, jsonify, current_app

from config import PATTERN_WINDOW_DAYS

from intake.validation import ReportValidator
from api.services.report_intake import ReportIntake
from api.services.triage_service import TriageService
from api.services.case_service import CaseService
from api.repositories.report_repository import ReportPersistence
from api.mappers.report_mapper import report_from_row, alert_from_row
from api.repositories.pattern_persistence import PatternPersistence
from api.services.pattern_detector import PatternDetector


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

    # 4. Find recent reports from the same unit and event type
    since = now - timedelta(days=PATTERN_WINDOW_DAYS)

    persistence = ReportPersistence()

    recent_rows = persistence.get_recent_reports(
        report.unit_id,
        report.event_type,
        since
    )

    all_reports = [
        report_from_row(row)
        for row in recent_rows
    ]

    # The new report is not in MySQL yet, so add it manually
    all_reports.append(report)

    # 5. Load existing alerts for this unit and event type
    pattern_persistence = PatternPersistence()

    alert_rows = pattern_persistence.get_alerts(
        report.unit_id,
        report.event_type
    )

    existing_alerts = [
        alert_from_row(row)
        for row in alert_rows
    ]

    # 6. Detect a pattern
    detector = PatternDetector()

    alert = detector.detect(
        report,
        all_reports,
        existing_alerts
    )

    # 7. Save report, case, notifications, identity and alert together
    persistence.save_report_bundle(
        report,
        case,
        notifications,
        identity,
        alert=alert
    )

    # 8. Return success response
    return jsonify({
        "report_id": str(report.report_id),
        "case_id": str(case.case_id),
        "priority": priority.value
    }), 201
