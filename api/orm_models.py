import uuid
from datetime import datetime, timezone
from sqlalchemy import CheckConstraint, CHAR
from api.extensions import db
from models.enums import (
    SeverityEstimate,
    CaseSeverity,
    Priority,
    CaseStatus,
    ActionStatus,
    ActionType,
    EventType,
    AlertStatus,
    Channel
)


#-------------------- EventReport --------------------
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


#-------------------- Reporter Identity --------------------

class ReporterIdentity(db.Model):
    """Stores reporter follow-up identity separately from the event report."""

    __tablename__ = "reporter_identity"

    report_id = db.Column(
        CHAR(36),
        db.ForeignKey("event_report.report_id"),
        primary_key=True
    )

    reporter_ref = db.Column(
        db.String(255),
        nullable=False
    )

    event_report = db.relationship(
        "EventReport",
        back_populates="reporter_identity"
    )

    def __repr__(self):
        return f"<ReporterIdentity {self.report_id}>"


#-------------------- Case --------------------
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


#-------------------- Action --------------------
class Action(db.Model):
    """SQLAlchemy model for corrective actions."""

    __tablename__ = "action"

    action_id = db.Column(
        CHAR(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    case_id = db.Column(
        CHAR(36),
        db.ForeignKey("case.case_id"),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=False
    )

    owner = db.Column(
        db.String(100),
        nullable=False
    )

    due_date = db.Column(
        db.Date,
        nullable=False
    )

    status = db.Column(
        db.Enum(
            ActionStatus,
            values_callable=lambda enum_class: [item.value for item in enum_class],
            native_enum=False
        ),
        nullable=False,
        default=ActionStatus.OPEN
    )

    action_type = db.Column(
        db.Enum(
            ActionType,
            values_callable=lambda enum_class: [item.value for item in enum_class],
            native_enum=False
        ),
        nullable=False,
        default=ActionType.OTHER
    )

    evidence_note = db.Column(
        db.Text,
        nullable=True
    )

    verified_by = db.Column(
        db.String(100),
        nullable=True
    )

    case = db.relationship(
        "Case",
        back_populates="actions"
    )

    def __repr__(self):
        return f"<Action {self.action_id}>"


#-------------------- Pattern Alert --------------------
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


#-------------------- Notification --------------------
class Notification(db.Model):
    """SQLAlchemy model for case notifications."""

    __tablename__ = "notification"

    id = db.Column(
        CHAR(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    case_id = db.Column(
        CHAR(36),
        db.ForeignKey("case.case_id"),
        nullable=False
    )

    recipient_role = db.Column(
        db.String(100),
        nullable=False
    )

    channel = db.Column(
        db.Enum(
            Channel,
            values_callable=lambda enum_class: [item.value for item in enum_class],
            native_enum=False
        ),
        nullable=False
    )

    status = db.Column(
        db.String(50),
        nullable=False
    )

    sent_at = db.Column(
        db.DateTime,
        nullable=True
    )

    case = db.relationship(
        "Case",
        back_populates="notifications"
    )

    def __repr__(self):
        return f"<Notification {self.id}>"

