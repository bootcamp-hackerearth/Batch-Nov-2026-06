
from api.extensions import db


class PatternAlertORM(db.Model):
    __tablename__ = "pattern_alert"

    alert_id = db.Column(db.CHAR(36), primary_key=True)

    unit_id = db.Column(db.String(50), nullable=False)

    event_type = db.Column(db.String(20), nullable=False)

    window_start = db.Column(db.Date, nullable=False)

    window_end = db.Column(db.Date, nullable=False)

    report_ids = db.Column(db.JSON, nullable=False)

    status = db.Column(
        db.String(20),
        nullable=False,
        server_default=db.text("'new'")
    )

    __table_args__ = (
        db.CheckConstraint(
            "event_type IN ('medication', 'fall', 'procedure', 'equipment', 'other')",
            name="chk_pattern_alert_event_type",
        ),
        db.CheckConstraint(
            "status IN ('new', 'reviewed', 'linked')",
            name="chk_pattern_alert_status",
        ),
        db.CheckConstraint(
            "window_start <= window_end",
            name="chk_pattern_alert_window",
        ),
    )
