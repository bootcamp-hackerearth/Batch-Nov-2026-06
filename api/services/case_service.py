from datetime import datetime, timezone

from models import CaseStatus, ActionStatus

from api.extensions import db
from api.repositories.case_repository import CaseRepository


class CaseService:

    def __init__(self):
        self.case_repository = CaseRepository()

    # 1. Retrieve case worklist
    def get_cases(self, status=None, priority=None):

        cases = self.case_repository.get_cases(
            status=status,
            priority=priority
        )

        now = datetime.now(timezone.utc)

        case_list = []

        for case in cases:

            opened_at = case.opened_at

            if opened_at.tzinfo is None:
                opened_at = opened_at.replace(tzinfo=timezone.utc)

            # Determine the end time
            if case.status == CaseStatus.CLOSED and case.closed_at:
                end_time = case.closed_at
            else:
                end_time = now

            if end_time.tzinfo is None:
                end_time = end_time.replace(tzinfo=timezone.utc)

            age_days = (end_time - opened_at).days

            case_list.append({
                "case_id": str(case.case_id),
                "severity": case.severity.value,
                "status": case.status.value,
                "age_days": age_days
            })

        return case_list

    # 2. Save investigation
    def save_investigation(self, case_id, root_cause):

        case = self.case_repository.get_case_by_id(case_id)

        if case is None:
            raise ValueError("case_not_found")

        if case.status == CaseStatus.CLOSED:
            raise ValueError("case_not_updatable")

        try:
            self.case_repository.update_investigation(
                case,
                root_cause
            )

            db.session.commit()

            return {
                "message": "Investigation saved successfully.",
                "case_id": str(case.case_id),
                "status": case.status.value,
                "root_cause": case.root_cause
            }

        except Exception:
            db.session.rollback()
            raise

    # 3. Close case
    def close_case(self, case_id, closing_note):

        case = self.case_repository.get_case_by_id(case_id)

        if case is None:
            raise ValueError("case_not_found")

        if case.status == CaseStatus.CLOSED:
            raise ValueError("case_already_closed")

        if case.status != CaseStatus.VERIFYING:
            raise ValueError("case_not_ready_to_close")

        # Check whether all actions are verified
        all_verified = all(
            action.status == ActionStatus.VERIFIED
            for action in case.actions
        )

        if not case.actions or not all_verified:
            raise ValueError("action_not_verified")

        try:
            self.case_repository.close_case(
                case,
                closing_note
            )

            db.session.commit()

            return {
                "status": case.status.value
            }

        except Exception:
            db.session.rollback()
            raise
