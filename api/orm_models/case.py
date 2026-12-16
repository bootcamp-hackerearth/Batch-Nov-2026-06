import uuid
from datetime import datetime, timezone
from sqlalchemy import CHAR
from api.extensions import db
from models.enums import (
    CaseSeverity,
    Priority,
    CaseStatus,
)

class Case(db.Model):
    """SQLAlchemy model for investigation cases."""

    __tablename__ = "case"

    case_id = db.Column(
        CHAR(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    report_id = db.Column(
        CHAR(36),
        db.ForeignKey("event_report.report_id"),
        nullable=False,
        unique=True
    )

    severity = db.Column(
        db.Enum(
            CaseSeverity,
            values_callable=lambda enum_class: [item.value for item in enum_class],
            native_enum=False
        ),
        nullable=False
    )

    priority = db.Column(
        db.Enum(
            Priority,
            values_callable=lambda enum_class: [item.value for item in enum_class],
            native_enum=False
        ),
        nullable=False
    )

    status = db.Column(
        db.Enum(
            CaseStatus,
            values_callable=lambda enum_class: [item.value for item in enum_class],
            native_enum=False
        ),
        nullable=False,
        default=CaseStatus.OPEN
    )

    root_cause = db.Column(
        db.JSON,
        nullable=False,
        default=lambda: {
            "people": None,
            "process": None,
            "equipment": None,
            "environment": None
        }
    )

    opened_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    closed_at = db.Column(
        db.DateTime,
        nullable=True
    )

    closing_note = db.Column(
        db.Text,
        nullable=True
    )

    event_report = db.relationship(
        "EventReport",
        back_populates="case"
    )

    actions = db.relationship(
        "Action",
        back_populates="case"
    )

    notifications = db.relationship(
        "Notification",
        back_populates="case"
    )

    def __repr__(self):
        return f"<Case {self.case_id}>"
