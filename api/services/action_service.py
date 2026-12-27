from models.enums import ActionStatus, CaseStatus

from api.extensions import db
from api.repositories.action_repository import ActionRepository


class ActionService:

    def __init__(self):
        self.action_repository = ActionRepository()

    # 1. Add a new action
    def add_action(self, case_id, action_data):

        case = self.action_repository.get_case_by_id(case_id)

        if case is None:
            raise ValueError("case_not_found")

        if case.status not in (
            CaseStatus.INVESTIGATING,
            CaseStatus.ACTIONS_OPEN
        ):
            raise ValueError("invalid_case_status")

        try:
            action = self.action_repository.create_action(
                case_id=case.case_id,
                description=action_data["description"],
                owner=action_data["owner"],
                due_date=action_data["due_date"],
                action_type=action_data["action_type"]
            )

            # Update case status
            self.action_repository.update_case_status(
                case,
                CaseStatus.ACTIONS_OPEN
            )

            db.session.commit()

            return {
                "action_id": str(action.action_id)
            }

        except Exception:
            db.session.rollback()
            raise

    # 2. Complete an action
    def complete_action(self, action_id, owner, evidence_note):

        action = self.action_repository.get_action_by_id(action_id)

        if action is None:
            raise ValueError("action_not_found")

        if owner != action.owner:
            raise ValueError("unauthorized")

        if action.status != ActionStatus.OPEN:
            raise ValueError("action_not_open")

        try:
            self.action_repository.complete_action(
                action,
                evidence_note
            )

            # Get all actions belonging to this case
            actions = self.action_repository.get_actions_by_case_id(
                action.case_id
            )

            # Check whether all actions are complete
            all_completed = all(
                item.status == ActionStatus.COMPLETE
                for item in actions
            )

            if all_completed:
                case = self.action_repository.get_case_by_id(
                    action.case_id
                )

                self.action_repository.update_case_status(
                    case,
                    CaseStatus.VERIFYING
                )

            db.session.commit()

            return {
                "status": action.status.value
            }

        except Exception:
            db.session.rollback()
            raise

    # 3. Verify an action
    def verify_action(self, action_id, verifier_id):

        action = self.action_repository.get_action_by_id(action_id)

        if action is None:
            raise ValueError("action_not_found")

        if verifier_id == action.owner:
            raise ValueError("unauthorized")

        if action.status != ActionStatus.COMPLETE:
            raise ValueError("action_not_complete")

        case = self.action_repository.get_case_by_id(
            action.case_id
        )

        if case.status != CaseStatus.VERIFYING:
            raise ValueError("case_not_ready_for_verification")

        try:
            self.action_repository.verify_action(
                action,
                verifier_id
            )

            db.session.commit()

            return {
                "status": action.status.value
            }

        except Exception:
            db.session.rollback()
            raise
