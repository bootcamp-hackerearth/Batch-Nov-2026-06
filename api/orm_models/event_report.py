import uuid
from datetime import datetime, timezone
from sqlalchemy import CheckConstraint, CHAR
from api.extensions import db
from models.enums import SeverityEstimate, EventType
    


class EventReport(db.Model):
    """SQLAlchemy model for submitted adverse event reports."""

    __tablename__ = "event_report"

    __table_args__ = (
        CheckConstraint(
            "CHAR_LENGTH(narrative) <= 1000",
            name="ck_event_report_narrative_max_1000"
        ),
    )

    report_id = db.Column(
        CHAR(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    event_at = db.Column(
        db.DateTime,
        nullable=False
    )

    unit_id = db.Column(
        db.Text,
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

    severity_estimate = db.Column(
        db.Enum(
            SeverityEstimate,
            values_callable=lambda enum_class: [item.value for item in enum_class],
            native_enum=False
        ),
        nullable=False
    )

    narrative = db.Column(
        db.Text,
        nullable=False
    )

    submitted_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    high_alert_medicine_tag = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    reporter_identity = db.relationship(
        "ReporterIdentity",
        back_populates="event_report",
        uselist=False
    )

    case = db.relationship(
        "Case",
        back_populates="event_report",
        uselist=False
    )

    def __repr__(self):
        return f"<EventReport {self.report_id}>"