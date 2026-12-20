from datetime import datetime, timezone
from uuid import uuid4

from api.extensions import db
from sqlalchemy import JSON

from models.enums import (
    CaseStatus,
    ActionStatus,
    ActionType,
    AlertStatus
)

class EventReport(db.Model):
    __tablename__ = "event_reports"

    report_id = db.Column(
        db.String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )

    event_at = db.Column(db.DateTime, nullable=False)
    unit_id = db.Column(db.String(100), nullable=False)

    event_type = db.Column(db.String(50), nullable=False)
    severity_estimate = db.Column(db.String(20), nullable=False)

    narrative = db.Column(db.String(1000), nullable=False)

    submitted_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    high_alert_medicine_tag = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )

class CaseRecord(db.Model):
    __tablename__ = "cases"

    case_id = db.Column(
        db.String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )

    report_id = db.Column(
        db.String(36),
        db.ForeignKey("event_reports.report_id"),
        nullable=False
    )

    severity = db.Column(db.String(20), nullable=False)
    priority = db.Column(db.String(20), nullable=False)
    status = db.Column(
        db.String(30),
        default=CaseStatus.OPEN.value,
        nullable=False
    )

    root_cause = db.Column(
        JSON,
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
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    closed_at = db.Column(db.DateTime, nullable=True)
    closing_note = db.Column(db.String(1000), nullable=True)

class ActionRecord(db.Model):
    __tablename__ = "actions"

    action_id = db.Column(
        db.String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )

    case_id = db.Column(
        db.String(36),
        db.ForeignKey("cases.case_id"),
        nullable=False
    )

    description = db.Column(db.String(1000), nullable=False)
    owner = db.Column(db.String(100), nullable=False)
    due_date = db.Column(db.Date, nullable=False)

    status = db.Column(
        db.String(20),
        default=ActionStatus.OPEN.value,
        nullable=False
    )

    action_type = db.Column(
        db.String(30),
        default=ActionType.OTHER.value,
        nullable=False
    )

    evidence_note = db.Column(db.String(1000), nullable=True)
    verified_by = db.Column(db.String(100), nullable=True)

class PatternAlertRecord(db.Model):
    __tablename__ = "pattern_alerts"

    alert_id = db.Column(
        db.String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )

    unit_id = db.Column(db.String(100), nullable=False)
    event_type = db.Column(db.String(50), nullable=False)

    window_start = db.Column(db.Date, nullable=False)
    window_end = db.Column(db.Date, nullable=False)

    report_ids = db.Column(JSON, nullable=False)

    status = db.Column(
        db.String(20),
        default=AlertStatus.NEW.value,
        nullable=False
    )

class NotificationRecord(db.Model):
    __tablename__ = "notifications"

    id = db.Column(
        db.String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )

    case_id = db.Column(
        db.String(36),
        db.ForeignKey("cases.case_id"),
        nullable=False
    )

    recipient_role = db.Column(db.String(100), nullable=False)
    channel = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(30), nullable=False)

    sent_at = db.Column(db.DateTime, nullable=True)

class ReporterIdentityRecord(db.Model):
    __tablename__ = "reporter_identities"

    report_id = db.Column(
        db.String(36),
        db.ForeignKey("event_reports.report_id"),
        primary_key=True
    )

    reporter_ref = db.Column(
        db.String(100),
        nullable=False
    )