from api.extensions import db


class ActionRepository:

    def save_action(self, action):
        db.session.add(action)