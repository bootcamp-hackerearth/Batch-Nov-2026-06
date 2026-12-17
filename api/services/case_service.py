from api.repositories.case_repository import CaseRepository
from models.enums import CaseStatus, Priority, ActionStatus
from api.extensions import db
from datetime import datetime, timezone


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

    def update_investigation(self, case_id, category, detail):
        valid_categories = (
            "people",
            "process",
            "equipment",
            "environment",
        )

        if category not in valid_categories:
            raise ValueError("Invalid root cause category.")

        if not isinstance(detail, str) or not detail.strip():
            raise ValueError(
                "Investigation detail must be a non-empty string."
            )

        case = self.repository.get_case_by_id(case_id)

        if case is None:
            raise LookupError("Investigation case not found.")

        if case.status == CaseStatus.CLOSED.value:
            raise PermissionError("A closed case cannot be modified.")

        root_cause = dict(case.root_cause)
        root_cause[category] = detail.strip()
        case.root_cause = root_cause

        if case.status == CaseStatus.OPEN.value:
            case.status = CaseStatus.INVESTIGATING.value

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

        return case.status

    def close_case(self, case_id, closing_note):
        case = self.repository.get_case_by_id(case_id)

        if case is None:
            raise LookupError("Investigation case not found.")

        if case.status == CaseStatus.CLOSED.value:
            raise PermissionError("Case is already closed.")

        if case.status != CaseStatus.VERIFYING.value:
            raise ValueError("Case must be in verifying status.")

        actions = case.actions

        if not actions:
            raise ValueError("Case must have at least one action.")

        if any(
            action.status != ActionStatus.VERIFIED.value
            for action in actions
        ):
            raise ValueError("All actions must be verified.")

        try:
            case.closing_note = closing_note.strip()
            case.closed_at = datetime.now(timezone.utc)
            case.status = CaseStatus.CLOSED.value

            db.session.commit()

        except Exception:
            db.session.rollback()
            raise

        return case.status