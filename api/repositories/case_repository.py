from api.orm_models import CaseORM

class CaseRepository:

    def get_cases(self, status=None, priority=None):
        query = CaseORM.query

        if status:
            query = query.filter_by(status=status)

        if priority:
            query = query.filter_by(priority=priority)

        return query.all()