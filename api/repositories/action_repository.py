from sqlalchemy import select

from api.extensions import db
from api.orm_models import Action, Case

from models.enums import ActionStatus


class ActionRepository:

    # 1. Retrieve action by ID
    def get_action_by_id(self, action_id):

        return db.session.get(Action, action_id)

    # 2. Retrieve case by ID
    def get_case_by_id(self, case_id):

        return db.session.get(Case, case_id)

    # 3. Create a new action
    def create_action(
        self,
        case_id,
        description,
        owner,
        due_date,
        action_type
    ):

        action = Action(
            case_id=case_id,
            description=description,
            owner=owner,
            due_date=due_date,
            action_type=action_type
        )

        db.session.add(action)

        return action

    # 4. Retrieve all actions belonging to a case
    def get_actions_by_case_id(self, case_id):

        stmt = select(Action).where(
            Action.case_id == case_id
        )

        actions = db.session.execute(stmt).scalars().all()

        return actions

    # 5. Update action completion details
    def complete_action(self, action, evidence_note):

        action.evidence_note = evidence_note
        action.status = ActionStatus.COMPLETE

        return action

    # 6. Update action verification details
    def verify_action(self, action, verifier_id):

        action.status = ActionStatus.VERIFIED
        action.verified_by = verifier_id

        return action

    # 7. Update case status
    def update_case_status(self, case, status):

        case.status = status

        return case
