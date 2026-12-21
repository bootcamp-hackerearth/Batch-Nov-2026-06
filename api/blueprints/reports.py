from datetime import datetime, timezone

from flask import Blueprint, current_app, request
from sqlalchemy.exc import SQLAlchemyError


from api.extensions import db
from api.orm_models import (
    EventReportModel,
    ReporterIdentityModel,
    CaseModel,
    NotificationModel,
)
from api.errors import (
    InvalidReportError,
    NarrativeTooLongError,
    PatientNameInNarrativeError,
)

from intake.exceptions import ValidationError
from models.event_report import EventReport
from models.enums import EventType, SeverityEstimate, CaseSeverity
from triage.rules import TriageRules
from api.services.pattern_detection import detect_patterns_for_report


reports_bp = Blueprint(
    "reports",
    __name__,
    url_prefix="/api/v1/reports",
)


def parse_event_datetime(value):
    """Parse an ISO-8601 date/time and convert it to naive UTC for MySQL."""
    if not isinstance(value, str):
        raise InvalidReportError("event_at must be an ISO-8601 date/time string.")

    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise InvalidReportError("event_at must be a valid ISO-8601 date/time.")

    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)

    return parsed.astimezone(timezone.utc).replace(tzinfo=None)


def validate_report_narrative(validator, narrative):
    """Reuse the Sprint 1 validator and translate its errors into API errors."""
    try:
        validator.check_narrative(narrative)
    except ValidationError as error:
        message = error.message

        if "1000 characters" in message:
            raise NarrativeTooLongError(message)

        if "patient names" in message:
            raise PatientNameInNarrativeError(message)

        raise InvalidReportError(message)


@reports_bp.post("")
def create_report():
    # 1. Ensure the request contains JSON.
    if not request.is_json:
        raise InvalidReportError("Request body must be JSON.")

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise InvalidReportError("Request body must be a JSON object.")

    # 2. Check required fields.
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
        raise InvalidReportError(
            f"Missing required fields: {', '.join(missing_fields)}"
        )

    # 3. Validate field types and values.
    unit_id = data["unit_id"]
    narrative = data["narrative"]
    high_alert = data.get("high_alert_medicine_tag", False)
    reporter_ref = data.get("reporter_ref")

    if not isinstance(unit_id, str) or not unit_id.strip():
        raise InvalidReportError("unit_id must be a non-empty string.")

    if not isinstance(narrative, str):
        raise InvalidReportError("narrative must be a string.")

    if not isinstance(high_alert, bool):
        raise InvalidReportError(
            "high_alert_medicine_tag must be true or false."
        )

    if reporter_ref is not None and (
        not isinstance(reporter_ref, str) or not reporter_ref.strip()
    ):
        raise InvalidReportError(
            "reporter_ref must be a non-empty string when provided."
        )

    try:
        event_type = EventType(data["event_type"])
        severity_estimate = SeverityEstimate(data["severity_estimate"])
    except ValueError:
        raise InvalidReportError(
            "Invalid event_type or severity_estimate value."
        )

    event_at = parse_event_datetime(data["event_at"])

    # 4. Reuse the Sprint 1 narrative validator.
    validator = current_app.extensions.get("report_validator")

    if validator is None:
        current_app.logger.error("Report validator was not configured.")
        raise RuntimeError("Report validator is not configured.")

    validate_report_narrative(validator, narrative)

    # 5. Build the existing Sprint 1 dataclass.
    report = EventReport(
        event_at=event_at.replace(tzinfo=timezone.utc),
        unit_id=unit_id.strip(),
        event_type=event_type,
        severity_estimate=severity_estimate,
        narrative=narrative,
        high_alert_medicine_tag=high_alert,
    )

    # 6. Reuse Sprint 1 triage rules.
    triage = TriageRules()
    case_severity, priority = triage.determine_triage(report)

    # 7. Create ORM records.
    report_record = EventReportModel(
        report_id=str(report.report_id),
        event_at=event_at,
        unit_id=report.unit_id,
        event_type=report.event_type.value,
        severity_estimate=report.severity_estimate.value,
        narrative=report.narrative,
        high_alert_medicine_tag=report.high_alert_medicine_tag,
    )

    case_record = CaseModel(
        report_id=str(report.report_id),
        severity=case_severity.value,
        priority=priority.value,
        status="open",
        root_cause={
            "people": None,
            "process": None,
            "equipment": None,
            "environment": None,
        },
    )

    # 8. Save report, case, identity and notifications atomically.
    try:
        db.session.add(report_record)
        db.session.flush()

        db.session.add(case_record)
        db.session.flush()

        detect_patterns_for_report(report_record)

        if reporter_ref is not None:
            identity_record = ReporterIdentityModel(
                report_id=str(report.report_id),
                reporter_ref=reporter_ref.strip(),
            )
            db.session.add(identity_record)

        # Every report gets a pending email notification.
        db.session.add(
            NotificationModel(
                case_id=case_record.case_id,
                recipient_role="safety_lead",
                channel="email",
                status="pending",
            )
        )

        # Serious reports additionally get an SMS notification.
        if case_severity in (CaseSeverity.MAJOR, CaseSeverity.DEATH):
            db.session.add(
                NotificationModel(
                    case_id=case_record.case_id,
                    recipient_role="safety_lead",
                    channel="sms",
                    status="pending",
                )
            )

        db.session.commit()

    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Failed to save report transaction.")
        raise

    # 9. Return the required response.
    return {
        "report_id": str(report_record.report_id),
        "case_id": str(case_record.case_id),
        "priority": priority.value,
    }, 201