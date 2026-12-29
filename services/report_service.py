
import time
from datetime import datetime, timezone
from api.orm_models import EventReport as EventReportDB, CaseRecord
from repositories.report_repository import ReportRepository
from intake.validation import ReportValidator
from intake.exceptions import ValidationError
from utilities.utilities import load_name_list
from triage.rules import TriageRules
from models.event_report import EventReport
from models.enums import EventType, SeverityEstimate
from services.pattern_service import PatternDetectionService

class ReportService:
    def __init__(self):
        self.repository = ReportRepository()

    def get_all_reports(self):
        return self.repository.get_all_reports()

    def submit_report(self, data):
        if not isinstance(data, dict):
            raise ValueError("Request body must be a JSON object.")
        required_fields = [
            "event_at",
            "unit_id",
            "event_type",
            "severity_estimate",
            "narrative"
        ]
        for field in required_fields:
            if field not in data or data[field] is None:
                raise ValueError(f"{field} is required.")
            if isinstance(data[field], str) and not data[field].strip():
                raise ValueError(f"{field} is required.")
        event_at = datetime.fromisoformat(data["event_at"])
        event_type = EventType(data["event_type"])
        severity_estimate = SeverityEstimate(data["severity_estimate"])
        report = EventReport(
            event_at=event_at,
            unit_id=data["unit_id"],
            event_type=event_type,
            severity_estimate=severity_estimate,
            narrative=data["narrative"],
            high_alert_medicine_tag=data.get("high_alert_medicine_tag", False)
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
        reporter_ref = data.get("reporter_ref")
        if reporter_ref is not None:
            if not isinstance(reporter_ref, str) or not reporter_ref.strip():
                raise ValueError(
                    "Reporter reference must be a non-empty string."
                )
            reporter_ref = reporter_ref.strip()
        notification_channels = []
        if severity_estimate == SeverityEstimate.DEATH:
            start_time = time.monotonic()
            notification_channels = ["email", "sms"]
        saved_report, saved_case = self.repository.save_report_bundle(
            report_record,
            case_record,
            reporter_ref,
            notification_channels
        )
        if notification_channels:
            elapsed_time = time.monotonic() - start_time
            print(f"Serious escalation completed in {elapsed_time:.2f} seconds.")
        pattern_service = PatternDetectionService()
        pattern_service.detect_patterns()
        return saved_report, saved_case
