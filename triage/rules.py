from models import (
    EventReport,
    CaseSeverity,
    SeverityEstimate,
    Priority,
    EventType,
    Case
)
from jobs.escalations import EscalationService


class TriageRules:

    def __init__(self):
        self.escalation_service = EscalationService()

    SEVERITY_MAPPING: dict[SeverityEstimate, CaseSeverity] = {
        SeverityEstimate.NO_HARM: CaseSeverity.NONE,
        SeverityEstimate.MINOR: CaseSeverity.MINOR,
        SeverityEstimate.MAJOR: CaseSeverity.MAJOR,
        SeverityEstimate.DEATH: CaseSeverity.DEATH
    }

    def determine_triage(self, report: EventReport) -> tuple[CaseSeverity, Priority]:

        case_severity = self.SEVERITY_MAPPING[report.severity_estimate]

        if case_severity in (CaseSeverity.MAJOR, CaseSeverity.DEATH):
            priority = Priority.HIGH

        elif (
            report.event_type == EventType.MEDICATION
            and report.high_alert_medicine_tag
        ):
            priority = Priority.HIGH

        else:
            priority = Priority.STANDARD

        return case_severity, priority

    def escalate_case(self, case: Case) -> None:
        
        if case.severity in (CaseSeverity.MAJOR, CaseSeverity.DEATH):
            self.escalation_service.escalate_serious_event(case)

        