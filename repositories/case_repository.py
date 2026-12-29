from datetime import datetime, timezone
from uuid import uuid4
from api.extensions import db
from api.orm_models import CaseRecord, ActionRecord, EventReport
class CaseRepository:
    @staticmethod
    def get_cases(status=None, priority=None):
        query = CaseRecord.query
        if status:
            query = query.filter_by(status=status)
        if priority:
            query = query.filter_by(priority=priority)
        return query.all()
    @staticmethod
    def get_case(case_id):
        return db.session.get(CaseRecord, case_id)
    @staticmethod
    def get_report(report_id):
        return db.session.get(EventReport, report_id)
    @staticmethod
    def get_actions(case_id):
        return ActionRecord.query.filter_by(case_id=case_id).all()
    @staticmethod
    def save_case(case):
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return case
    @staticmethod
    def save_action(action, case):
        try:
            db.session.add(action)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return action