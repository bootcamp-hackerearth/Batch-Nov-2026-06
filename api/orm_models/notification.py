import uuid
from sqlalchemy import CHAR
from api.extensions import db
from models.enums import Channel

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

