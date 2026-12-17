
from api.extensions import db
from api.time_utils import to_db
from api.orm_models.case_orm import CaseORM


class CasePersistence:

    def list_cases(self, status=None, priority=None):

        # 1. Start a query on the Case table
        query = db.session.query(CaseORM)

        # 2. Filter by status if provided
        if status is not None:
            query = query.filter(CaseORM.status == status)

        # 3. Filter by priority if provided
        if priority is not None:
            query = query.filter(CaseORM.priority == priority)

        # 4. Oldest cases first
        query = query.order_by(CaseORM.opened_at.asc())

        # 5. Execute the query and return the results
        return query.all()

    def get_case(self, case_id):

        return db.session.get(CaseORM, str(case_id))

    def save_case(self, case):

        try:
            row = db.session.get(CaseORM, str(case.case_id))

            if row is None:
                raise ValueError("Case does not exist.")

            row.root_cause = dict(case.root_cause)
            row.status = case.status.value
            row.closed_at = to_db(case.closed_at)
            row.closing_note = case.closing_note

            db.session.commit()

        except Exception:
            db.session.rollback()
            raise

