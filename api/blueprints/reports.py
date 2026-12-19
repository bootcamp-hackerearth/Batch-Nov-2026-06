import time
from config import SERIOUS_ESCALATION_SECONDS
from flask import Blueprint, request, jsonify
from datetime import datetime
from models import EventType, SeverityEstimate, Channel, CaseSeverity
from intake import ReportValidator, ValidationError
from patterns.detection_service import PatternDetectionService
from triage import TriageRules
from jobs.escalations import EscalationService
from utilities.utilities import load_name_list
from api.orm_models import (
    EventReport,
    ReporterIdentity,
    Case,
    Notification as NotificationRecord
)
from api.extensions import db


name_list = load_name_list("data/name_list.json")
validator = ReportValidator(name_list)

report_bp = Blueprint(
    "report_submission",
    __name__,
    url_prefix="/api/v1/reports"
)

@report_bp.route("", methods=["POST"])
def submit_report():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be a valid JSON object."
        }), 422

    required_fields = [
        "event_at",
        "unit_id",
        "event_type",
        "severity_estimate",
        "narrative"
    ]

    missing_fields = [
        field for field in required_fields
        if field not in data
    ]

    if missing_fields:
        return jsonify({
            "error": "missing_fields",
            "message": f"Missing required fields: {', '.join(missing_fields)}"
        }), 422
        
    for field in required_fields:
        if not isinstance(data[field], str):
            return jsonify({
                "error": "invalid_field",
                "message": f"{field} must be a string."
            }), 422

    for field in required_fields:
        if not data[field].strip():
            return jsonify({
                "error": "invalid_field",
                "message": f"{field} cannot be empty."
            }), 422

    try:
        validator.check_narrative(data["narrative"])
    except ValidationError as error:
        return jsonify({
            "error": "invalid_narrative",
            "message": str(error)
        }), 422

    if "high_alert_medicine_tag" in data:
        if not isinstance(data["high_alert_medicine_tag"], bool):
            return jsonify({
                "error": "invalid_field",
                "message": "high_alert_medicine_tag must be a boolean."
            }), 422
    data.setdefault("high_alert_medicine_tag", False)

    try:
        event_at = datetime.fromisoformat(data["event_at"])
    except ValueError:
        return jsonify({
            "error": "invalid_event_at",
            "message": "event_at must be a valid ISO 8601 date-time."
        }), 422

    if data["event_type"] not in [item.value for item in EventType]:
        return jsonify({
            "error": "invalid_event_type",
            "message": "Invalid event_type."
        }), 422

    if data["severity_estimate"] not in [
        item.value for item in SeverityEstimate
    ]:
        return jsonify({
            "error": "invalid_severity_estimate",
            "message": "Invalid severity_estimate."
        }), 422

    event_type = EventType(data["event_type"])
    severity_estimate = SeverityEstimate(data["severity_estimate"])

    if "reporter_ref" in data:
        if not isinstance(data["reporter_ref"], str) or not data["reporter_ref"].strip():
            return jsonify({
                "error": "invalid_reporter_ref",
                "message": "reporter_ref must be a non-empty string."
            }), 422

    try:
        report = EventReport(
                event_at=event_at,
                unit_id=data["unit_id"],
                event_type=event_type,
                severity_estimate=severity_estimate,
                narrative=data["narrative"],
                high_alert_medicine_tag=data["high_alert_medicine_tag"]
            )

        db.session.add(report)
        db.session.flush() #Executes pending SQL statements.

        pattern_service = PatternDetectionService()
        pattern_service.detect_patterns()

        if "reporter_ref" in data:
            reporter_identity = ReporterIdentity(
                report_id=report.report_id,
                reporter_ref=data["reporter_ref"].strip()
            )

            db.session.add(reporter_identity)

        triage_rules = TriageRules()
        case_severity, priority = triage_rules.determine_triage(report)

        case = Case(
            report_id=report.report_id,
            severity=case_severity,
            priority=priority
        )
        db.session.add(case)
        db.session.flush()

        escalation_service = EscalationService()
        start_time = time.monotonic()
        if case_severity in (CaseSeverity.MAJOR, CaseSeverity.DEATH):
            for channel in (Channel.EMAIL, Channel.SMS):
                notification = NotificationRecord(
                    case_id=case.case_id,
                    recipient_role="safety_lead",
                    channel=channel,
                    status="pending"
                )

                db.session.add(notification)
                escalation_service.simulate_delivery(notification)
                
            elapsed_time = time.monotonic() - start_time
            if elapsed_time <= SERIOUS_ESCALATION_SECONDS:
                print("Escalation completed within 60 seconds.")
            else:
                print("Escalation deadline exceeded.")

        db.session.commit()

    except Exception:
        db.session.rollback()
        raise
    

    return jsonify({
        "report_id": str(report.report_id),
        "case_id": str(case.case_id),
        "priority": priority.value
    }), 201