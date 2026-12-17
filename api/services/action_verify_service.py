from models.enums import ActionStatus
from exceptions import (
    ActionNotFoundError,
    ActionStateError,
    ActionNotCompleteError,
    OwnerPermissionError,
    InvalidActionError,
    CaseNotFoundError,
)

from api.repositories.action_persistence import ActionPersistence
from api.repositories.case_persistence import CasePersistence
from api.mappers.case_mapper import case_from_row
from api.services.action_status_helper import refresh_case_status


class ActionVerifyService:

    def __init__(self):
        self.action_persistence = ActionPersistence()
        self.case_persistence = CasePersistence()

    def verify(self, action_id, verifier_id):

        # 1. Find the action
        action = self.action_persistence.get_action(action_id)

        if action is None:
            raise ActionNotFoundError("Action not found.")

        # 2. Validate verifier ID
        if not isinstance(verifier_id, str) or not verifier_id.strip():
            raise InvalidActionError("Verifier ID is required.")

        verifier_id = verifier_id.strip()

        # 3. Verifier cannot be the action owner
        if verifier_id == action.owner.strip():
            raise OwnerPermissionError(
                "The action owner cannot verify their own action."
            )

        # 4. Action must be completed first
        if action.status == ActionStatus.OPEN:
            raise ActionNotCompleteError(
                "Action must be completed before verification."
            )

        # 5. Action cannot be verified twice
        if action.status == ActionStatus.VERIFIED:
            raise ActionStateError("Action is already verified.")

        # 6. Mark action as verified
        action.status = ActionStatus.VERIFIED
        action.verified_by = verifier_id

        # 7. Find the case
        case_row = self.case_persistence.get_case(action.case_id)

        if case_row is None:
            raise CaseNotFoundError("Case not found.")

        case = case_from_row(case_row)

        # 8. Get all actions belonging to this case
        actions = self.action_persistence.get_actions_for_case(
            action.case_id
        )

        # 9. Update the matching action in our list
        for item in actions:
            if item.action_id == action.action_id:
                item.status = action.status
                item.verified_by = action.verified_by

        # 10. Recalculate case status
        refresh_case_status(case, actions)

        # 11. Save action and case together
        self.action_persistence.save_action_and_case(action, case)

        return action