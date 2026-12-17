from triage.rules import TriageRules

class TriageService:

    def __init__(self):
        self.triage_rules = TriageRules()

    def triage_report(self, report):
        case_severity, priority = (
            self.triage_rules.determine_triage(report)
        )

        return case_severity, priority