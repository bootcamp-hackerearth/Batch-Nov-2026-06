from datetime import datetime, timezone

from api.extensions import db
from api.orm_models import Case


class CaseRepository:

    def get_cases(self, status=None, priority=None):

        query = db.select(Case)

        if status:
            query = query.where(Case.status == status)

        if priority:
            query = query.where(Case.priority == priority)

        # Display oldest cases first
        query = query.order_by(Case.opened_at.asc())

        cases = db.session.execute(query).scalars().all()

        return cases

    def get_case_by_id(self, case_id):

        return db.session.get(Case, case_id)

    def update_investigation(self, case, root_cause):

        updated_root_cause = case.root_cause.copy()
        updated_root_cause.update(root_cause)

        case.root_cause = updated_root_cause
        case.status = case.status.__class__.INVESTIGATING

        return case

    def close_case(self, case, closing_note):

        case.closing_note = closing_note
        case.status = case.status.__class__.CLOSED
        case.closed_at = datetime.now(timezone.utc)

        return case
