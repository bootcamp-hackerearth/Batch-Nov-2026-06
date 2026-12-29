from api.orm_models import CaseORM
from api.extensions import db

class CaseRepository:

    def get_cases(self, status=None, priority=None):
        query = CaseORM.query

        if status is not None:
            query = query.filter_by(status=status)

        if priority is not None:
            query = query.filter_by(priority=priority)

        return query.all()

    def get_case_by_id(self, case_id):
        return db.session.get(CaseORM, case_id)

    def get_cases_by_report_ids(self, report_ids):
        if not report_ids:
            return []

        return CaseORM.query.filter(
            CaseORM.report_id.in_(report_ids)
        ).all()