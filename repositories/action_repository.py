from api.extensions import db
from api.orm_models import ActionRecord, CaseRecord

class ActionRepository:
    # API: Get all actions with optional filters

    @staticmethod
    def get_actions(case_id=None, status=None):
        query = ActionRecord.query
        if case_id:
            query = query.filter_by(case_id=case_id)
        if status:
            query = query.filter_by(status=status)
        return query.all()
    
    # API 5 and 6: Find an action by its ID
    @staticmethod
    def get_action(action_id):
        return db.session.get(ActionRecord, action_id)

    
    # API 5: Find the case associated with an action
    @staticmethod
    def get_case(case_id):
        return db.session.get(CaseRecord, case_id)
    
    # API 5 and 6: Save action and case status changes
    @staticmethod
    def save_action(action, case=None):
        try:
            if case is not None:
                db.session.add(case)
            db.session.add(action)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return action