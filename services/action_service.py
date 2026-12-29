from repositories.action_repository import ActionRepository
from models.enums import ActionStatus


class ActionService:

    def __init__(self):
        self.repository = ActionRepository()

    # API: Get all actions with optional filters
    def get_actions(self, case_id=None, status=None):

        return self.repository.get_actions(case_id, status)


    # API 5: Complete a corrective action
    def complete_action(self, action_id, data):

        # Validate request body
        if not isinstance(data, dict):
            raise ValueError("Request body must be a JSON object.")

        owner = data.get("owner")
        evidence_note = data.get("evidence_note")

        if not isinstance(owner, str) or not owner.strip():
            raise ValueError("Owner is required.")

        if not isinstance(evidence_note, str) or not evidence_note.strip():
            raise ValueError("Evidence note is required.")

        # Find the requested action
        action = self.repository.get_action(action_id)

        if action is None:
            raise LookupError("Action not found.")

        # Only the assigned owner can complete the action
        if action.owner != owner.strip():
            raise PermissionError(
                "Only the assigned owner can complete this action."
            )

        if action.status != ActionStatus.OPEN.value:
            raise ValueError("Only open actions can be completed.")

        # Update action completion details
        action.status = ActionStatus.COMPLETE.value
        action.evidence_note = evidence_note.strip()

        # Update the associated case status
        case = self.repository.get_case(action.case_id)

        if case and case.status != "closed":

            actions = self.repository.get_actions(action.case_id)

            if all(
                item.status in (
                    ActionStatus.COMPLETE.value,
                    ActionStatus.VERIFIED.value
                )
                for item in actions
            ):
                case.status = "verifying"

            else:
                case.status = "actions_open"

        return self.repository.save_action(action, case)


    # API 6: Verify a corrective action
    def verify_action(self, action_id, data):

        # Validate request body
        if not isinstance(data, dict):
            raise ValueError("Request body must be a JSON object.")

        verifier_id = data.get("verifier_id")

        if not isinstance(verifier_id, str) or not verifier_id.strip():
            raise ValueError("Verifier ID is required.")

        # Find the requested action
        action = self.repository.get_action(action_id)

        if action is None:
            raise LookupError("Action not found.")

        if action.status != ActionStatus.COMPLETE.value:
            raise ValueError("Only completed actions can be verified.")

        # Prevent the action owner from verifying their own action
        if action.owner == verifier_id.strip():
            raise PermissionError(
                "Action owner cannot verify their own action."
            )

        # Update verification details
        action.status = ActionStatus.VERIFIED.value
        action.verified_by = verifier_id.strip()

        return self.repository.save_action(action)