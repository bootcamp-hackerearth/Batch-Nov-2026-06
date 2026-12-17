
from models.enums import ActionStatus, CaseStatus
from exceptions import (
    ActionNotFoundError,
    ActionStateError,
    OwnerPermissionError,
    InvalidActionError,
    CaseNotFoundError,
)
from api.repositories.action_persistence import ActionPersistence
from api.repositories.case_persistence import CasePersistence
from api.mappers.case_mapper import case_from_row


class ActionCompleteService:

    def __init__(self):
        self.action_persistence = ActionPersistence()
        self.case_persistence = CasePersistence()

    def complete(self, action_id, actor, evidence_note):

        # 1. Find the action
        action = self.action_persistence.get_action(action_id)

        if action is None:
            raise ActionNotFoundError("Action not found.")

        # 2. Check whether the caller is the owner
        if actor.strip() != action.owner.strip():
            raise OwnerPermissionError(
                "Only the action owner can complete this action."
            )

        # 3. Validate evidence note
        if not isinstance(evidence_note, str) or not evidence_note.strip():
            raise InvalidActionError("Evidence note is required.")

        # 4. Action must currently be open
        if action.status != ActionStatus.OPEN:
            raise ActionStateError(
                "Only open actions can be completed."
            )

        # 5. Mark action as complete
        action.status = ActionStatus.COMPLETE
        action.evidence_note = evidence_note.strip()

        # 6. Find the associated case
        case_row = self.case_persistence.get_case(action.case_id)

        if case_row is None:
            raise CaseNotFoundError("Case not found.")

        case = case_from_row(case_row)

        # 7. Check all actions for this case
        actions = self.action_persistence.get_actions_for_case(
            action.case_id
        )

        for item in actions:
            if item.action_id == action.action_id:
                item.status = action.status

        all_finished = all(
            item.status in (ActionStatus.COMPLETE, ActionStatus.VERIFIED)
            for item in actions
        )

        # 8. Move case to verifying if all actions are finished
        if all_finished:
            case.status = CaseStatus.VERIFYING

        # 9. Save action and case together
        self.action_persistence.save_action_and_case(action, case)

        return action
