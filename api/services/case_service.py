
from models import Case, CaseSeverity, Channel
from jobs.escalations import EscalationService


class CaseService:

    def __init__(self):
        self.escalation_service = EscalationService()

    def open_case(self, report, severity, priority):

        # 1. Create Case dataclass
        case = Case(
            report_id=report.report_id,
            severity=severity,
            priority=priority
        )

        # 2. Prepare notification list
        notifications = []

        # 3. Create notifications for serious cases
        if case.severity in (
            CaseSeverity.MAJOR,
            CaseSeverity.DEATH
        ):

            for channel in (Channel.EMAIL, Channel.SMS):

                notification = (
                    self.escalation_service.create_notification(
                        case_id=case.case_id,
                        recipient_role="safety_lead",
                        channel=channel
                    )
                )

                # Simulate notification delivery
                self.escalation_service.simulate_delivery(
                    notification
                )

                notifications.append(notification)

        # 4. Return Case and notifications
        return case, notifications
