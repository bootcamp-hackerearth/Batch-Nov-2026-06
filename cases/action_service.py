from datetime import date,timedelta
from uuid import UUID, uuid4
from models.action import Action
from models.enums import ActionStatus, ActionType, CaseStatus
from exceptions import OwnerPermissionError


class ActionService:

    def __init__(self, repository):
        self.repository = repository

    # 1. Add a new action to a case
    def add_action(
        self,
        case_id: UUID,
        description: str,
        owner: str,
        due_date: date,
        action_type: ActionType = ActionType.OTHER
    ) -> Action:

        cases = self.repository.load_cases()

        case = next((c for c in cases if c.case_id == case_id), None)

        if case is None:
            raise ValueError("Case not found.")

        if case.status == CaseStatus.CLOSED:
            raise ValueError("Cannot add actions to a closed case.")

        if due_date < date.today():
            raise ValueError("Due date cannot be in the past.")

        action = Action(
            case_id=case_id,
            description=description,
            owner=owner,
            due_date=due_date,
            action_type=action_type
        )

        actions = self.repository.load_actions()
        actions.append(action)

        self.repository.save_actions(actions)

        # Update case status
        case.status = CaseStatus.ACTIONS_OPEN
        self.repository.save_cases(cases)

        return action

    # 2. Mark an action as complete
    def complete_action(
        self,
        action_id: UUID,
        owner: str,
        evidence_note: str
    ) -> Action:

        actions = self.repository.load_actions()

        action = next(
            (a for a in actions if a.action_id == action_id),
            None
        )

        if action is None:
            raise ValueError("Action not found.")

        if action.owner != owner:
            raise OwnerPermissionError("Only the assigned owner can complete this action.")

        if action.status != ActionStatus.OPEN:
            raise ValueError("Only open actions can be completed.")

        if not evidence_note.strip():
            raise ValueError("Evidence note is required.")

        action.status = ActionStatus.COMPLETE
        action.evidence_note = evidence_note

        self.repository.save_actions(actions)
        self._update_case_status(action.case_id)


        return action

    # 3. Verify an action
    def verify_action(
        self,
        action_id: UUID,
        verifier_id: str
    ) -> Action:

        actions = self.repository.load_actions()

        action = next(
            (a for a in actions if a.action_id == action_id),
            None
        )

        if action is None:
            raise ValueError("Action not found.")

        if action.status != ActionStatus.COMPLETE:
            raise ValueError("Only completed actions can be verified.")

        if action.owner == verifier_id:
            raise OwnerPermissionError("Action owner cannot verify their own action.")

        action.status = ActionStatus.VERIFIED
        action.verified_by = verifier_id

        self.repository.save_actions(actions)

        return action

    # 4. Get all actions belonging to a case
    def get_actions_by_case(self, case_id: UUID):

        actions = self.repository.load_actions()

        return [
            action for action in actions
            if action.case_id == case_id
        ]

    # 5. Get overdue actions
    def get_overdue_actions(self):

        actions = self.repository.load_actions()
        today = date.today()

        return [
            action for action in actions
            if action.status != ActionStatus.VERIFIED
            and action.due_date < today
        ]




    def get_overdue_by_7_days_actions(self):

        actions = self.repository.load_actions()
        today = date.today()
        seven_days_ago = today - timedelta(days=7)

        return [
            action for action in actions
            if action.status != ActionStatus.VERIFIED
            and action.due_date <= seven_days_ago
        ]

    def get_overdue_by_21_days_actions(self):
    
            actions = self.repository.load_actions()
            today = date.today()
            twenty_one_days_ago = today - timedelta(days=21)
    
            return [
                action for action in actions
                if action.status != ActionStatus.VERIFIED
                and action.due_date <= twenty_one_days_ago
            ]


    # 6. Determine escalation level
    def get_escalation_level(self, action: Action):

        if action.status == ActionStatus.VERIFIED:
            return None

        overdue_days = (date.today() - action.due_date).days

        if overdue_days >= 21:
            return "quality_committee"

        elif overdue_days >= 7:
            return "unit_manager"

        return None

    # Internal helper: update case status
    def _update_case_status(self, case_id: UUID):

        actions = self.get_actions_by_case(case_id)

        if not actions:
            return

        cases = self.repository.load_cases()

        case = next(
            (c for c in cases if c.case_id == case_id),
            None
        )

        if case is None or case.status == CaseStatus.CLOSED:
            return

        if all(a.status == ActionStatus.COMPLETE or a.status == ActionStatus.VERIFIED for a in actions):
            case.status = CaseStatus.VERIFYING

        else:
            case.status = CaseStatus.ACTIONS_OPEN

        self.repository.save_cases(cases)

    def fail_verification(self, action_id: UUID, verifier_id: str) -> Action:

        actions = self.repository.load_actions()

        action = next(
            (a for a in actions if a.action_id == action_id),
            None
        )

        if action is None:
            raise ValueError("Action not found.")

        if action.status != ActionStatus.COMPLETE:
            raise ValueError("Only completed actions can be failed verification.")

        if action.owner == verifier_id:
            raise OwnerPermissionError("Action owner cannot fail their own action.")

        action.status = ActionStatus.OPEN
        action.verified_by = None

        self.repository.save_actions(actions)
        self._update_case_status(action.case_id)

        return action

    def view_actions_by_case(self, case_id: UUID):

        actions = self.repository.load_actions()

        case_actions = [
            action for action in actions
            if action.case_id == case_id
        ]

        if not case_actions:
            print("\nNo actions found for this case.")
            return

        print("\n========== CASE ACTIONS ==========")

        for i, action in enumerate(case_actions, start=1):
            print(f"\nAction {i}")
            print(f"Action ID    : {action.action_id}")
            print(f"Description  : {action.description}")
            print(f"Owner        : {action.owner}")
            print(f"Due Date     : {action.due_date}")
            print(f"Type         : {action.action_type.value}")
            print(f"Status       : {action.status.value}")
            print(f"Evidence     : {action.evidence_note or 'N/A'}")
            print(f"Verified By  : {action.verified_by or 'N/A'}")

        print("\n=================================")