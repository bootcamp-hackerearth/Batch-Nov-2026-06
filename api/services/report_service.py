from datetime import datetime, timezone
import logging
from api.services.pattern_service import PatternService
from api.extensions import db
from api.repositories.report_repository import ReportRepository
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
from triage import TriageRules
from intake.exceptions import ValidationError
from utilities.utilities import load_name_list

logger = logging.getLogger(__name__)

class ReportService:

    def __init__(self, repository=None, pattern_service=None):
        self.repository = repository or ReportRepository()
        self.pattern_service = pattern_service or PatternService()

    def submit_report(self, data):

        try:
            event_at = datetime.fromisoformat(
                data["event_at"].replace("Z", "+00:00")
            )
        except ValueError:
            raise ValidationError(
                "event_at must be a valid ISO 8601 date and time."
            )

        if event_at.tzinfo is None or event_at.utcoffset() is None:
            raise ValidationError(
                "event_at must include timezone information."
            )

        event_at = event_at.astimezone(timezone.utc)

        try:
            event_type = EventType(data["event_type"])
        except ValueError:
            raise ValidationError("Invalid event_type.")
        
        try:
            severity_estimate = SeverityEstimate(data["severity_estimate"])
        except ValueError:
            raise ValidationError("Invalid severity_estimate.")

        # Validate unit_id
        if not isinstance(data["unit_id"], str) or not data["unit_id"].strip():
            raise ValidationError("unit_id must be a non-empty string.")

        unit_id = data["unit_id"].strip()

        if len(unit_id) > 100:
            raise ValidationError(
                "unit_id must not exceed 100 characters."
            )

        # Validate narrative
        if not isinstance(data["narrative"], str):
            raise ValidationError("Narrative must be a string.")

        if not data["narrative"].strip():
            raise ValidationError("Narrative cannot be empty.")

        narrative = data["narrative"].strip()

        high_alert_medicine_tag = data.get(
            "high_alert_medicine_tag",
            False,
        )

        if not isinstance(high_alert_medicine_tag, bool):
            raise ValidationError(
                "high_alert_medicine_tag must be a Boolean."
            )

        report = EventReport(
            event_at=event_at,
            unit_id=unit_id,
            event_type=event_type,
            severity_estimate=severity_estimate,
            narrative=narrative,
            high_alert_medicine_tag=high_alert_medicine_tag,
        )

        # Narrative validation
        validator = ReportValidator(load_name_list("data/name_list.json"))
        validator.check_narrative(report.narrative)

        # Triage
        triage_rules = TriageRules()
        case_severity, priority = triage_rules.determine_triage(report)

        # Case creation
        new_case = Case(
            report_id=report.report_id,
            severity=case_severity,
            priority=priority,
        )

        report_record = EventReportORM(
            report_id=str(report.report_id),
            event_at=report.event_at.replace(tzinfo=None),
            unit_id=report.unit_id,
            event_type=report.event_type.value,
            severity_estimate=report.severity_estimate.value,
            narrative=report.narrative,
            submitted_at=report.submitted_at.replace(tzinfo=None),
            high_alert_medicine_tag=report.high_alert_medicine_tag,
        )

        case_record = CaseORM(
            case_id=str(new_case.case_id),
            report_id=str(new_case.report_id),
            severity=new_case.severity.value,
            priority=new_case.priority.value,
            status=new_case.status.value,
            root_cause=new_case.root_cause,
            opened_at=new_case.opened_at.astimezone(timezone.utc).replace(tzinfo=None),
        )

        # Optional reporter identity
        identity_record = None

        reporter_ref = data.get("reporter_ref")

        if reporter_ref:
            identity_record = ReporterIdentityORM(
                report_id=str(report.report_id),
                reporter_ref=reporter_ref.strip(),
            )

        # Serious event notification
        notification_records = []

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
                    sent_at=notification.sent_at.astimezone(timezone.utc).replace(tzinfo=None),
                )

                notification_records.append(notification_record)
        try:
            self.repository.save_submission(
                report_record=report_record,
                case_record=case_record,
                identity_record=identity_record,
                notification_records=notification_records,
            )

            db.session.commit()

        except Exception:
            db.session.rollback()
            raise

        # Pattern detection after successful report submission
        try:
            self.pattern_service.detect_patterns()

        except Exception:
            logger.exception(
                "Pattern detection failed after report submission."
            )

        return {
            "report_id": str(report.report_id),
            "case_id": str(new_case.case_id),
            "priority": priority.value,
        }