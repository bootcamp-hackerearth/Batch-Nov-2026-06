
import time
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify

from api.extensions import db
from api.orm_models import (
    EventReport as EventReportDB,
    CaseRecord,
    ReporterIdentityRecord,
    NotificationRecord
)
from intake.validation import ReportValidator
from intake.exceptions import ValidationError
from utilities.utilities import load_name_list
from triage.rules import TriageRules
from models.event_report import EventReport
from models.enums import EventType, SeverityEstimate
from api.pattern_service import PatternDetectionService 


reports_bp = Blueprint("reports", __name__, url_prefix="/api/v1")


@reports_bp.route("/reports", methods=["POST"])
def submit_report():

    data = request.get_json(silent=True)

    #if data is not a JSON object sends 422 error
    if not isinstance(data, dict):
        return jsonify({
            "error": "validation_error",
            "message": "Request body must be a JSON object."
        }), 422

    required_fields = [
        "event_at",
        "unit_id",
        "event_type",
        "severity_estimate",
        "narrative"
    ]

    for field in required_fields:
        if field not in data or data[field] is None:
            return jsonify({
                "error": "validation_error",
                "message": f"{field} is required."
            }), 422

        if isinstance(data[field], str) and not data[field].strip():
            return jsonify({
                "error": "validation_error",
                "message": f"{field} is required."
            }), 422

    try:
        event_at = datetime.fromisoformat(data["event_at"])

        event_type = EventType(data["event_type"])
        severity_estimate = SeverityEstimate(data["severity_estimate"])

        report = EventReport(
            event_at=event_at,
            unit_id=data["unit_id"],
            event_type=event_type,
            severity_estimate=severity_estimate,
            narrative=data["narrative"],
            high_alert_medicine_tag=data.get(
                "high_alert_medicine_tag", False
            )
        )

        name_list = load_name_list("data/name_list.json")
        validator = ReportValidator(name_list)
        validator.check_narrative(report.narrative)

        triage = TriageRules()
        severity, priority = triage.determine_triage(report)

        report_record = EventReportDB(
            report_id=str(report.report_id),
            event_at=report.event_at,
            unit_id=report.unit_id,
            event_type=report.event_type.value,
            severity_estimate=report.severity_estimate.value,
            narrative=report.narrative,
            submitted_at=report.submitted_at,
            high_alert_medicine_tag=report.high_alert_medicine_tag
        )

        case_record = CaseRecord(
            report_id=str(report.report_id),
            severity=severity.value,
            priority=priority.value
        )

       # First save the report
        db.session.add(report_record)
        db.session.flush()

        # Save reporter identity separately when provided
        reporter_ref = data.get("reporter_ref")

        if reporter_ref is not None:
            if not isinstance(reporter_ref, str) or not reporter_ref.strip():
                raise ValueError(
                    "Reporter reference must be a non-empty string."
                )

            identity_record = ReporterIdentityRecord(
                report_id=str(report.report_id),
                reporter_ref=reporter_ref.strip()
            )

            db.session.add(identity_record)

        # Now save the case
        db.session.add(case_record)

        # Ensure case_id is generated before creating notifications
        db.session.flush()
       

        # T-01: Serious event escalation
        if severity_estimate == SeverityEstimate.DEATH:

            start_time = time.monotonic()

            for channel in ("email", "sms"):
                notification = NotificationRecord(
                    case_id=case_record.case_id,
                    recipient_role="safety_lead",
                    channel=channel,
                    status="sent",
                    sent_at=datetime.now(timezone.utc)
                )

                db.session.add(notification)

            db.session.commit()

            elapsed_time = time.monotonic() - start_time

            print(f"Serious escalation completed in {elapsed_time:.2f} seconds.")

        else:
            db.session.commit()

        # Detect recurring patterns after saving the report
        pattern_service = PatternDetectionService()
        pattern_service.detect_patterns()

        return jsonify({
            "report_id": report_record.report_id,
            "case_id": case_record.case_id,
            "priority": case_record.priority
        }), 201

    except ValidationError as error:
        db.session.rollback()
        return jsonify({
            "error": "validation_error",
            "message": error.message
        }), 422

    except (ValueError, TypeError, KeyError) as error:
        db.session.rollback()
        return jsonify({
            "error": "validation_error",
            "message": str(error)
        }), 422

    except Exception:
        db.session.rollback()
        raise
