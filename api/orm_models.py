
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import CheckConstraint, Index
from sqlalchemy.dialects.mysql import CHAR, JSON

from api.extensions import db


def generate_uuid():
    return str(uuid4())


def utc_now():
    # MySQL DATETIME stores a naive UTC value.
    return datetime.now(timezone.utc).replace(tzinfo=None)


# =====================================================
# 1. EVENT REPORT MODEL
# =====================================================

class EventReportModel(db.Model):

    __tablename__ = "event_report"

    __table_args__ = (
        CheckConstraint(
            "event_type IN "
            "('medication', 'fall', 'procedure', 'equipment', 'other')",
            name="chk_event_type"
        ),
        CheckConstraint(
            "severity_estimate IN "
            "('no_harm', 'minor', 'major', 'death')",
            name="chk_severity_estimate"
        ),
        CheckConstraint(
            "CHAR_LENGTH(narrative) <= 1000",
            name="chk_narrative_length"
        ),
    )

    report_id = db.Column(
        CHAR(36),
        primary_key=True,
        default=generate_uuid
    )

    event_at = db.Column(db.DateTime, nullable=False)

    unit_id = db.Column(
        db.String(100),
        nullable=False
    )

    event_type = db.Column(
        db.String(30),
        nullable=False
    )

    severity_estimate = db.Column(
        db.String(30),
        nullable=False
    )

    narrative = db.Column(
        db.String(1000),
        nullable=False
    )

    submitted_at = db.Column(
        db.DateTime,
        nullable=False,
        default=utc_now
    )

    high_alert_medicine_tag = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    # One report can have one case.
    case = db.relationship(
        "CaseModel",
        back_populates="report",
        uselist=False
    )

    # Reporter identity is stored separately.
    reporter_identity = db.relationship(
        "ReporterIdentityModel",
        back_populates="report",
        uselist=False
    )


# =====================================================
# 2. REPORTER IDENTITY MODEL
# =====================================================

class ReporterIdentityModel(db.Model):

    __tablename__ = "reporter_identity"

    report_id = db.Column(
        CHAR(36),
        db.ForeignKey("event_report.report_id"),
        primary_key=True
    )

    reporter_ref = db.Column(
        db.String(100),
        nullable=False
    )

    report = db.relationship(
        "EventReportModel",
        back_populates="reporter_identity"
    )


# =====================================================
# 3. CASE MODEL
# =====================================================

class CaseModel(db.Model):

    __tablename__ = "case"

    __table_args__ = (
        CheckConstraint(
            "severity IN ('none', 'minor', 'major', 'death')",
            name="chk_case_severity"
        ),
        CheckConstraint(
            "priority IN ('standard', 'high')",
            name="chk_case_priority"
        ),
        CheckConstraint(
            "status IN "
            "('open', 'investigating', 'actions_open', "
            "'verifying', 'closed')",
            name="chk_case_status"
        ),
    )

    case_id = db.Column(
        CHAR(36),
        primary_key=True,
        default=generate_uuid
    )

    report_id = db.Column(
        CHAR(36),
        db.ForeignKey("event_report.report_id"),
        nullable=False,
        unique=True
    )

    severity = db.Column(
        db.String(30),
        nullable=False
    )

    priority = db.Column(
        db.String(20),
        nullable=False
    )

    status = db.Column(
        db.String(30),
        nullable=False,
        default="open"
    )

    root_cause = db.Column(
        JSON,
        nullable=False
    )

    opened_at = db.Column(
        db.DateTime,
        nullable=False,
        default=utc_now
    )

    closed_at = db.Column(
        db.DateTime,
        nullable=True
    )

    closing_note = db.Column(
        db.Text,
        nullable=True
    )

    report = db.relationship(
        "EventReportModel",
        back_populates="case"
    )

    actions = db.relationship(
        "ActionModel",
        back_populates="case"
    )

    notifications = db.relationship(
        "NotificationModel",
        back_populates="case"
    )


# =====================================================
# 4. ACTION MODEL
# =====================================================

class ActionModel(db.Model):

    __tablename__ = "action"

    __table_args__ = (
        CheckConstraint(
            "status IN ('open', 'complete', 'verified')",
            name="chk_action_status"
        ),
        CheckConstraint(
            "action_type IN ('system_change', 'training', 'other')",
            name="chk_action_type"
        ),
        Index("idx_action_case", "case_id"),
        Index("idx_action_due_date", "due_date"),
    )

    action_id = db.Column(
        CHAR(36),
        primary_key=True,
        default=generate_uuid
    )

    case_id = db.Column(
        CHAR(36),
        db.ForeignKey("case.case_id"),
        nullable=False
    )

    description = db.Column(
        db.String(500),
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
        db.String(20),
        nullable=False,
        default="open"
    )

    action_type = db.Column(
        db.String(30),
        nullable=False,
        default="other"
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
        "CaseModel",
        back_populates="actions"
    )


# =====================================================
# 5. NOTIFICATION MODEL
# =====================================================

class NotificationModel(db.Model):

    __tablename__ = "notification"

    __table_args__ = (
        CheckConstraint(
            "channel IN ('email', 'sms')",
            name="chk_notification_channel"
        ),
        Index("idx_notification_case", "case_id"),
    )

    # Dataclass field is named id.
    # Database column is named notification_id.
    id = db.Column(
        "notification_id",
        CHAR(36),
        primary_key=True,
        default=generate_uuid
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
        db.String(20),
        nullable=False
    )

    status = db.Column(
        db.String(30),
        nullable=False
    )

    sent_at = db.Column(
        db.DateTime,
        nullable=True
    )

    case = db.relationship(
        "CaseModel",
        back_populates="notifications"
    )


# =====================================================
# 6. PATTERN ALERT MODEL
# =====================================================

class PatternAlertModel(db.Model):

    __tablename__ = "pattern_alert"

    __table_args__ = (
        CheckConstraint(
            "status IN ('new', 'reviewed', 'linked')",
            name="chk_alert_status"
        ),
        CheckConstraint(
            "window_start <= window_end",
            name="chk_pattern_window"
        ),
    )

    alert_id = db.Column(
        CHAR(36),
        primary_key=True,
        default=generate_uuid
    )

    unit_id = db.Column(
        db.String(100),
        nullable=False
    )

    event_type = db.Column(
        db.String(30),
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

    # Store UUIDs as a JSON array of strings.
    report_ids = db.Column(
        JSON,
        nullable=False
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="new"
    )
