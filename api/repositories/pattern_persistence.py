
from api.extensions import db
from api.orm_models.pattern_alert_orm import PatternAlertORM


class PatternPersistence:

    def get_alerts(self, unit_id, event_type):
        return (
            db.session.query(PatternAlertORM)
            .filter(
                PatternAlertORM.unit_id == unit_id,
                PatternAlertORM.event_type == event_type.value,
            )
            .all()
        )

    def list_alerts(self, status=None):
        query = db.session.query(PatternAlertORM)

        if status is not None:
            query = query.filter(
                PatternAlertORM.status == status.value
            )

        return query.order_by(
            PatternAlertORM.window_end.desc()
        ).all()
