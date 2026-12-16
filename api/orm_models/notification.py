from uuid import uuid4

from sqlalchemy import CheckConstraint

from api.extensions import db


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
