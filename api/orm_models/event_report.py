from datetime import datetime, timezone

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
        uselist=False,
    )

    reporter_identity = db.relationship(
        "ReporterIdentityORM",
        back_populates="report",
        uselist=False,
    )
