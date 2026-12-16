
from api.extensions import db


class NotificationORM(db.Model):
    __tablename__ = "notification"

    id = db.Column(db.CHAR(36), primary_key=True)

    case_id = db.Column(
        db.CHAR(36),
        db.ForeignKey("case.case_id"),
        nullable=False
    )

    recipient_role = db.Column(db.String(30), nullable=False)

    channel = db.Column(db.String(10), nullable=False)

    sent_at = db.Column(db.DateTime, nullable=False)

    status = db.Column(
        db.String(20),
        nullable=False,
        server_default=db.text("'sent'")
    )

    __table_args__ = (
        db.CheckConstraint(
            "recipient_role IN ('safety_lead', 'safety_officer', 'unit_manager', 'quality_committee')",
            name="chk_notification_role"
        ),
        db.CheckConstraint(
            "channel IN ('email', 'sms')",
            name="chk_notification_channel"
        ),
    )

    case = db.relationship(
        "CaseORM",
        back_populates="notifications"
    )
