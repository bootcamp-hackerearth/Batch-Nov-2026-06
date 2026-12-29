
from api.extensions import db
from api.orm_models import EventReport, PatternAlertRecord


class PatternRepository:

    def get_all_reports(self):
        return EventReport.query.order_by(
            EventReport.submitted_at
        ).all()

    def get_all_alerts(self):
        return PatternAlertRecord.query.all()

    def add_alert(self, alert):
        db.session.add(alert)

    def save_changes(self):
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
