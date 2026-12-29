from api.extensions import db
from api.orm_models import EventReportORM, PatternAlertORM


class PatternRepository:

    def get_all_reports(self):
        return EventReportORM.query.all()

    def get_all_alerts(self):
        return PatternAlertORM.query.all()

    def save_alerts(self, alerts):
        db.session.add_all(alerts)