from datetime import date

from api.extensions import db
from api.repositories.action_repository import ActionRepository
from api.repositories.case_repository import CaseRepository
from api.orm_models import ActionORM
from models.enums import ActionType, CaseStatus

class ActionService:

    def __init__(self, action_repository=None, case_repository=None):
        self.action_repository = action_repository or ActionRepository()
        self.case_repository = case_repository or CaseRepository()

    def add_action(
        self,
        case_id,
        description,
        owner,
        due_date,
        action_type_value="other",
    ):
        try:
            action_type = ActionType(action_type_value)
        except (ValueError, TypeError):
            raise ValueError("Invalid action type.") from None

        if due_date < date.today():
            raise ValueError("Due date cannot be in the past.")

        case = self.case_repository.get_case_by_id(case_id)

        if case is None:
            raise LookupError("Case not found.")

        if case.status == CaseStatus.CLOSED.value:
            raise PermissionError("Cannot add actions to a closed case.")

        # Create action
        action = ActionORM(
            case_id=case_id,
            description=description.strip(),
            owner=owner.strip(),
            due_date=due_date,
            action_type=action_type.value,
        )

        # Update case status
        case.status = CaseStatus.ACTIONS_OPEN.value

        # Persist both changes in one transaction
        try:
            self.action_repository.save_action(action)
            db.session.commit()

        except Exception:
            db.session.rollback()
            raise

        return action.action_id