
from datetime import date, datetime, timezone
from uuid import UUID

from models.action import Action
from models.enums import ActionType, CaseStatus

from exceptions import (
    CaseNotFoundError,
    CaseClosedError,
    PastDueDateError,
    InvalidActionError
)

from api.mappers.case_mapper import case_from_row
from api.repositories.case_persistence import CasePersistence
from api.repositories.action_persistence import ActionPersistence


class ActionApiService:

    def __init__(self):
        self.case_persistence = CasePersistence()
        self.action_persistence = ActionPersistence()

    def add(self, case_id, data):

        # 1. Find the case in MySQL
        row = self.case_persistence.get_case(case_id)

        if row is None:
            raise CaseNotFoundError("Case not found.")

        # 2. Convert ORM object into Case dataclass
        case = case_from_row(row)

        # 3. Validate description
        description = data.get("description")

        if not isinstance(description, str) or not description.strip():
            raise InvalidActionError("Description is required.")

        # 4. Validate owner
        owner = data.get("owner")

        if not isinstance(owner, str) or not owner.strip():
            raise InvalidActionError("Owner is required.")

        # 5. Validate due date
        due_date_value = data.get("due_date")

        if not isinstance(due_date_value, str):
            raise InvalidActionError("Due date must be YYYY-MM-DD.")

        try:
            due_date = date.fromisoformat(due_date_value)
        except ValueError:
            raise InvalidActionError("Invalid due date. Use YYYY-MM-DD.")

        if due_date.isoformat() != due_date_value:
            raise InvalidActionError("Due date must be YYYY-MM-DD.")

        # 6. Validate action type
        action_type_value = data.get("type", ActionType.OTHER.value)

        if not isinstance(action_type_value, str):
            raise InvalidActionError("Invalid action type.")

        try:
            action_type = ActionType(action_type_value)
        except ValueError:
            raise InvalidActionError("Invalid action type.")

        # 7. Get today's date in UTC
        today = datetime.now(timezone.utc).date()

        # 8. Check whether case is closed
        if case.status == CaseStatus.CLOSED:
            raise CaseClosedError("Cannot add actions to a closed case.")

        # 9. Check due date
        if due_date < today:
            raise PastDueDateError("Due date cannot be in the past.")

        # 10. Create Action dataclass
        action = Action(
            case_id=case.case_id,
            description=description.strip(),
            owner=owner.strip(),
            due_date=due_date,
            action_type=action_type
        )

        # 11. Update case status
        case.status = CaseStatus.ACTIONS_OPEN

        # 12. Save action and case together
        self.action_persistence.add_action_and_update_case(
            action,
            case
        )

        return action
