import uuid
from sqlalchemy import CHAR
from api.extensions import db
from models.enums import EventType, AlertStatus

class PatternAlert(db.Model):
    """SQLAlchemy model for detected event patterns."""

    __tablename__ = "pattern_alert"

    alert_id = db.Column(
        CHAR(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    unit_id = db.Column(
        db.String(100),
        nullable=False
    )

    event_type = db.Column(
        db.Enum(
            EventType,
            values_callable=lambda enum_class: [item.value for item in enum_class],
            native_enum=False
        ),
        nullable=False
    )

    window_start = db.Column(
        db.Date,
        nullable=False
    )

    window_end = db.Column(
        db.Date,
        nullable=False
    )

    report_ids = db.Column(
        db.JSON,
        nullable=False,
        default=list
    )

    status = db.Column(
        db.Enum(
            AlertStatus,
            values_callable=lambda enum_class: [item.value for item in enum_class],
            native_enum=False
        ),
        nullable=False,
        default=AlertStatus.NEW
    )

    def __repr__(self):
        return f"<PatternAlert {self.alert_id}>"

