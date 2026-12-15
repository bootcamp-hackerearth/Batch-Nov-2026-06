from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import CheckConstraint
from api.extensions import db


class EventReportORM(db.Model):
    __tablename__ = "event_report"

    __table_args__ = (
        CheckConstraint(
            "CHAR_LENGTH(narrative) <= 1000",
            name="check_narrative_length",
        ),
    )

    report_id = db.Column(db.String(36), primary_key=True)
    event_at = db.Column(db.DateTime, nullable=False)
    unit_id = db.Column(db.String(100), nullable=False)
    event_type = db.Column(db.String(50), nullable=False)
    severity_estimate = db.Column(db.String(50), nullable=False)
    narrative = db.Column(db.Text, nullable=False)
    submitted_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    high_alert_medicine_tag = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    case = db.relationship(
        "CaseORM",
        back_populates="report",
        uselist=False, # returns one object, not a list
    )

    reporter_identity = db.relationship(
        "ReporterIdentityORM",
        back_populates="report",
        uselist=False,
    )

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
        unique=True, # one case <=> one report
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
        default=lambda: datetime.now(timezone.utc),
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

class ActionORM(db.Model):
    __tablename__ = "action"

    __table_args__ = (
        CheckConstraint(
            "status IN ('open', 'complete', 'verified')",
            name="check_action_status",
        ),
        CheckConstraint(
            "type IN ('system_change', 'training', 'other')",
            name="check_action_type",
        ),
    )

    action_id = db.Column(
        db.String(36),
        primary_key=True,
        default=lambda: str(uuid4()),
    )

    case_id = db.Column(
        db.String(36),
        db.ForeignKey("case.case_id"),
        nullable=False,
    )

    description = db.Column(db.Text, nullable=False)
    owner = db.Column(db.String(100), nullable=False)
    due_date = db.Column(db.Date, nullable=False)

    status = db.Column(
        db.String(20),
        nullable=False,
        default="open",
    )

    action_type = db.Column(
        "type",
        db.String(30),
        nullable=False,
        default="other",
    )

    evidence_note = db.Column(db.Text, nullable=True)
    verified_by = db.Column(db.String(100), nullable=True)

    case = db.relationship(
        "CaseORM",
        back_populates="actions",
    )

class PatternAlertORM(db.Model):
    __tablename__ = "pattern_alert"

    __table_args__ = (
        CheckConstraint(
            "status IN ('new', 'reviewed', 'linked')",
            name="check_alert_status",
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

class NotificationORM(db.Model):
    __tablename__ = "notification"

    __table_args__ = (
        CheckConstraint(
            "channel IN ('email', 'sms')",
            name="check_notification_channel",
        ),
    )

    id = db.Column(
        db.String(36),
        primary_key=True,
        default=lambda: str(uuid4()),
    )

    case_id = db.Column(
        db.String(36),
        db.ForeignKey("case.case_id"),
        nullable=False,
    )

    recipient_role = db.Column(db.String(50), nullable=False)
    channel = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(30), nullable=False)

    sent_at = db.Column(db.DateTime, nullable=True)

    case = db.relationship(
        "CaseORM",
        back_populates="notifications",
    )


class ReporterIdentityORM(db.Model):
    __tablename__ = "reporter_identity"

    report_id = db.Column(
        db.String(36),
        db.ForeignKey("event_report.report_id"),
        primary_key=True,
    )

    reporter_ref = db.Column(
        db.Text,
        nullable=False,
    )

    report = db.relationship(
        "EventReportORM",
        back_populates="reporter_identity",
    )