
from api.extensions import db
from api.orm_models.action_orm import ActionORM
from api.orm_models.case_orm import CaseORM

from api.mappers.action_mappers import action_from_row
from exceptions import ActionNotFoundError, CaseNotFoundError


class ActionPersistence:

    def add_action_and_update_case(self, action, case):

        try:
            # 1. Convert Action dataclass into ActionORM
            action_row = ActionORM(
                action_id=str(action.action_id),
                case_id=str(action.case_id),
                description=action.description,
                owner=action.owner,
                due_date=action.due_date,
                status=action.status.value,
                action_type=action.action_type.value,
                evidence_note=action.evidence_note,
                verified_by=action.verified_by
            )

            # 2. Add action to database session
            db.session.add(action_row)

            # 3. Find the existing case in MySQL
            case_row = db.session.get(
                CaseORM,
                str(case.case_id)
            )

            if case_row is None:
                raise ValueError("Case does not exist.")

            # 4. Update the case status
            case_row.status = case.status.value

            # 5. Save both changes together
            db.session.commit()

        except Exception:
            # Undo all changes if anything fails
            db.session.rollback()
            raise

    def get_action(self, action_id):
        row = db.session.get(ActionORM, str(action_id))

        if row is None:
            return None

        return action_from_row(row)


    def get_actions_for_case(self, case_id):
        rows = (
            db.session.query(ActionORM)
            .filter_by(case_id=str(case_id))
            .all()
        )

        return [action_from_row(row) for row in rows]


    def save_action_and_case(self, action, case):
        try:
            action_row = db.session.get(
                ActionORM, str(action.action_id)
            )

            if action_row is None:
                raise ActionNotFoundError("Action not found.")

            case_row = db.session.get(
                CaseORM, str(case.case_id)
            )

            if case_row is None:
                raise CaseNotFoundError("Case not found.")

            # Update action
            action_row.status = action.status.value
            action_row.evidence_note = action.evidence_note
            action_row.verified_by = action.verified_by

            # Update case
            case_row.status = case.status.value

            # Save both together
            db.session.commit()

        except Exception:
            db.session.rollback()
            raise
