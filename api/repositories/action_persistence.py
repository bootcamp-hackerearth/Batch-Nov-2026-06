
from api.extensions import db
from api.orm_models.action_orm import ActionORM
from api.orm_models.case_orm import CaseORM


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
