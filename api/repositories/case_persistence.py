
from api.extensions import db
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
