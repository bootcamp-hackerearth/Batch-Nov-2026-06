from uuid import uuid4

from sqlalchemy import CheckConstraint

from api.extensions import db


class PatternAlertORM(db.Model):
    __tablename__ = "pattern_alert"

    __table_args__ = (
        CheckConstraint(
            "status IN ('new', 'reviewed', 'linked')",
            name="check_alert_status",
        ),

        CheckConstraint(
            "window_start <= window_end",
            name="check_alert_window_dates",
        ),
    )

    alert_id = db.Column(
        db.String(36),
        primary_key=True,
        default=lambda: str(uuid4()),
    )

    unit_id = db.Column(db.String(100), nullable=False)
    event_type = db.Column(db.String(50), nullable=False)

    window_start = db.Column(db.Date, nullable=False)
    window_end = db.Column(db.Date, nullable=False)

    report_ids = db.Column(db.JSON, nullable=False)

    status = db.Column(
        db.String(20),
        nullable=False,
        default="new",
    )
