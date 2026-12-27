import time

from config import SERIOUS_ESCALATION_SECONDS

from models import Channel, CaseSeverity
from api.services.detection_service import PatternDetectionService
from triage import TriageRules
from jobs.escalations import EscalationService

from api.extensions import db
from api.repositories.report_repository import ReportRepository


class ReportService:

    def __init__(self):
        self.report_repository = ReportRepository()
        self.pattern_service = PatternDetectionService()
        self.triage_rules = TriageRules()
        self.escalation_service = EscalationService()

    def submit_report(self, report_data):

        try:
            # 1. Save the event report
            report = self.report_repository.create_report(
                report_data
            )

            # 2. Detect recurring patterns
            self.pattern_service.detect_patterns()

            # 3. Save reporter identity if provided
            if report_data.get("reporter_ref"):
                self.report_repository.create_reporter_identity(
                    report.report_id,
                    report_data["reporter_ref"]
                )

            # 4. Determine case severity and priority
            case_severity, priority = (
                self.triage_rules.determine_triage(report)
            )

            # 5. Create investigation case
            case = self.report_repository.create_case(
                report_id=report.report_id,
                severity=case_severity,
                priority=priority
            )

            # 6. Handle serious-event escalation
            if case_severity in (
                CaseSeverity.MAJOR,
                CaseSeverity.DEATH
            ):
                start_time = time.monotonic()

                for channel in (Channel.EMAIL, Channel.SMS):

                    notification = (
                        self.report_repository.create_notification(
                            case_id=case.case_id,
                            recipient_role="safety_lead",
                            channel=channel
                        )
                    )

                    self.escalation_service.simulate_delivery(
                        notification
                    )

                elapsed_time = time.monotonic() - start_time

                if elapsed_time <= SERIOUS_ESCALATION_SECONDS:
                    print("Escalation completed within 60 seconds.")
                else:
                    print("Escalation deadline exceeded.")

            # 7. Commit all database changes
            db.session.commit()

            return {
                "report_id": str(report.report_id),
                "case_id": str(case.case_id),
                "priority": priority.value
            }

        except Exception:
            db.session.rollback()
            raise
