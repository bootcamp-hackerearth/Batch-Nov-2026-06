from api.extensions import db
from api.orm_models import ActionORM


class ActionRepository:

    def save_action(self, action):
        db.session.add(action)

    def get_action_by_id(self, action_id):
        return db.session.get(ActionORM, action_id)


    def get_actions_by_case_id(self, case_id):
        return ActionORM.query.filter_by(case_id=case_id).all()