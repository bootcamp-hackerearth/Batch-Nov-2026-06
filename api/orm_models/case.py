from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import CheckConstraint

from api.extensions import db


class CaseORM(db.Model):
    __tablename__ = "case"

    __table_args__ = (
        CheckConstraint(
            "severity IN ('none', 'minor', 'major', 'death')",
            name="check_case_severity",
        ),
        CheckConstraint(
            "priority IN ('standard', 'high')",
            name="check_case_priority",
        ),
        CheckConstraint(
            "status IN ('open', 'investigating', 'actions_open', 'verifying', 'closed')",
            name="check_case_status",
        ),
    )

    case_id = db.Column(
        db.String(36),
        primary_key=True,
        default=lambda: str(uuid4()),
    )

    report_id = db.Column(
        db.String(36),
        db.ForeignKey("event_report.report_id"),
        nullable=False,
        unique=True,
    )

    severity = db.Column(db.String(20), nullable=False)
    priority = db.Column(db.String(20), nullable=False)

    status = db.Column(
        db.String(30),
        nullable=False,
        default="open",
    )

    root_cause = db.Column(
        db.JSON,
        nullable=False,
        default=lambda: {
            "people": None,
            "process": None,
            "equipment": None,
            "environment": None,
        },
    )

    opened_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )

    closed_at = db.Column(db.DateTime, nullable=True)
    closing_note = db.Column(db.Text, nullable=True)

    report = db.relationship(
        "EventReportORM",
        back_populates="case",
    )

    actions = db.relationship(
        "ActionORM",
        back_populates="case",
    )

    notifications = db.relationship(
        "NotificationORM",
        back_populates="case",
    )
