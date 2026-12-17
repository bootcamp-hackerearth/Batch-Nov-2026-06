from api.repositories.case_repository import CaseRepository
from models.enums import CaseStatus, Priority


class CaseService:

    def __init__(self, repository=None):
        self.repository = repository or CaseRepository()

    def get_cases(self, status=None, priority=None):
        # Validate status
        if status is not None and status not in {
            item.value for item in CaseStatus
        }:
            raise ValueError("Invalid case status.")

        # Validate priority
        if priority is not None and priority not in {
            item.value for item in Priority
        }:
            raise ValueError("Invalid case priority.")

        cases = self.repository.get_cases(
            status=status,
            priority=priority,
        )

        return [
            {
                "case_id": case.case_id,
                "report_id": case.report_id,
                "severity": case.severity,
                "priority": case.priority,
                "status": case.status,
                "root_cause": case.root_cause,
                "opened_at": case.opened_at.isoformat(),
                "closed_at": (
                    case.closed_at.isoformat()
                    if case.closed_at else None
                ),
            }
            for case in cases
        ]