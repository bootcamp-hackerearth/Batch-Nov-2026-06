from api.repositories.case_repository import CaseRepository
from models.enums import CaseStatus, Priority, ActionStatus
from api.extensions import db
from datetime import datetime, timezone
from api.errors import (
    APIValidationError,
    ResourceNotFoundError,
    ResourceConflictError,
)


class CaseService:

    @staticmethod
    def _format_utc(value):
        if value is None:
            return None

        return value.replace(tzinfo=timezone.utc).isoformat()

    def __init__(self, repository=None):
        self.repository = repository or CaseRepository()

    def get_cases(self, status=None, priority=None):
        # Validate status
        if status is not None and status not in {
            item.value for item in CaseStatus
        }:
            raise APIValidationError("Invalid case status.")

        # Validate priority
        if priority is not None and priority not in {
            item.value for item in Priority
        }:
            raise APIValidationError("Invalid case priority.")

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
                "opened_at": self._format_utc(case.opened_at),
                "closed_at": self._format_utc(case.closed_at),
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
            raise APIValidationError("Invalid root cause category.")

        if not isinstance(detail, str) or not detail.strip():
            raise APIValidationError(
                "Investigation detail must be a non-empty string."
            )

        case = self.repository.get_case_by_id(case_id)

        if case is None:
            raise ResourceNotFoundError("Investigation case not found.")

        if case.status == CaseStatus.CLOSED.value:
            raise ResourceConflictError("A closed case cannot be modified.")

        # Validate existing root cause data
        if not isinstance(case.root_cause, dict):
            raise APIValidationError(
                "Case root cause data is invalid."
            )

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

        if not isinstance(closing_note, str) or not closing_note.strip():
            raise APIValidationError(
                "Closing note must be a non-empty string."
            )
        case = self.repository.get_case_by_id(case_id)

        if case is None:
            raise ResourceNotFoundError("Investigation case not found.")

        if case.status == CaseStatus.CLOSED.value:
            raise ResourceConflictError("Case is already closed.")

        if case.status != CaseStatus.VERIFYING.value:
            raise APIValidationError("Case must be in verifying status.")

        actions = case.actions

        if not actions:
            raise APIValidationError("Case must have at least one action.")

        if any(
            action.status != ActionStatus.VERIFIED.value
            for action in actions
        ):
            raise APIValidationError("All actions must be verified.")

        try:
            case.closing_note = closing_note.strip()
            case.closed_at = datetime.now(timezone.utc).replace(tzinfo=None)
            case.status = CaseStatus.CLOSED.value

            db.session.commit()

        except Exception:
            db.session.rollback()
            raise

        return case.status