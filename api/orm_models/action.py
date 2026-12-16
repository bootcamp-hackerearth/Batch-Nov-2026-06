import uuid
from sqlalchemy import CHAR
from api.extensions import db
from models.enums import ActionStatus, ActionType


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

