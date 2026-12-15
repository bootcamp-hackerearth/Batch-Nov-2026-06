from datetime import datetime
from flask import Blueprint, request, jsonify

from api.extensions import db
from api.orm_models import (
    EventReportORM,
    CaseORM,
    ReporterIdentityORM,
    NotificationORM,
)

from models import (
    EventReport,
    EventType,
    SeverityEstimate,
    Case,
    CaseSeverity,
    Channel,
)
from intake import ReportValidator
from intake.exceptions import ValidationError
from triage import TriageRules

from utilities.utilities import load_name_list


reports_bp = Blueprint("reports", __name__)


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
            "message": "reporter_ref must be a non_empty string. Omit it for anonymous reporting."
        }), 400
    
    try:
        event_at = datetime.fromisoformat(
            data["event_at"].replace("Z", "+00:00")
        )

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
            ),
        )

        validator = ReportValidator(
            load_name_list("data/name_list.json")
        )
        validator.check_narrative(report.narrative)

        triage_rules = TriageRules()
        case_severity, priority = triage_rules.determine_triage(report)

        new_case = Case(
            report_id=report.report_id,
            severity=case_severity,
            priority=priority,
        )

        report_record = EventReportORM(
            report_id=str(report.report_id),
            event_at=report.event_at,
            unit_id=report.unit_id,
            event_type=report.event_type.value,
            severity_estimate=report.severity_estimate.value,
            narrative=report.narrative,
            submitted_at=report.submitted_at,
            high_alert_medicine_tag=report.high_alert_medicine_tag,
        )

        case_record = CaseORM(
            case_id=str(new_case.case_id),
            report_id=str(new_case.report_id),
            severity=new_case.severity.value,
            priority=new_case.priority.value,
            status=new_case.status.value,
            root_cause=new_case.root_cause,
            opened_at=new_case.opened_at,
        )

        db.session.add(report_record)
        db.session.add(case_record)

        reporter_ref = data.get("reporter_ref")

        if reporter_ref:
            identity_record = ReporterIdentityORM(
                report_id=str(report.report_id),
                reporter_ref=reporter_ref,
            )
            db.session.add(identity_record)

        if case_severity in (CaseSeverity.MAJOR, CaseSeverity.DEATH):
            escalation_service = triage_rules.escalation_service

            for channel in (Channel.EMAIL, Channel.SMS):
                notification = escalation_service.create_notification(
                    case_id=new_case.case_id,
                    recipient_role="safety_lead",
                    channel=channel,
                )

                escalation_service.simulate_delivery(notification)

                notification_record = NotificationORM(
                    id=str(notification.id),
                    case_id=str(notification.case_id),
                    recipient_role=notification.recipient_role,
                    channel=notification.channel.value,
                    status=notification.status,
                    sent_at=notification.sent_at,
                )

                db.session.add(notification_record)

        db.session.commit()

        return jsonify({
            "report_id": str(report.report_id),
            "case_id": str(new_case.case_id),
            "priority": priority.value,
        }), 201

    except ValidationError as error:
        db.session.rollback()
        return jsonify({
            "error": "validation_error",
            "message": error.message,
        }), 422

    except (ValueError, TypeError, AttributeError) as error:
        db.session.rollback()
        return jsonify({
            "error": "invalid_request",
            "message": str(error),
        }), 400

    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "internal_server_error",
            "message": "Unable to submit the report."
        }), 500
