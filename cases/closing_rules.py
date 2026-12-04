from datetime import datetime

from models.case import Case
from models.action import Action
from models.enums import CaseStatus, ActionStatus
from exceptions import CaseClosedError, CaseNotClosableError


class ClosingRules:
    def check_can_close(self, case: Case, actions: list[Action],closing_note: str,) -> None:
        if case.status == CaseStatus.CLOSED:
            raise CaseClosedError("Case is already closed")

        if case.status != CaseStatus.VERIFYING:
            raise CaseNotClosableError("Case must be in verifying status")

        if not actions:
            raise CaseNotClosableError("Case must have at least one action")

        if any(action.status != ActionStatus.VERIFIED for action in actions):
            raise CaseNotClosableError("All actions must be verified")

        if not closing_note or not closing_note.strip():
            raise CaseNotClosableError("Closing note cannot be blank")

    def close_case(self, case: Case, actions: list[Action], *, closing_note: str, now: datetime,) -> Case:
        self.check_can_close(case, actions, closing_note)

        case.closing_note = closing_note.strip()
        case.closed_at = now
        case.status = CaseStatus.CLOSED

        return case