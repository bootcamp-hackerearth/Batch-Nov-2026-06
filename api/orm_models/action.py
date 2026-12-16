from uuid import uuid4

from sqlalchemy import CheckConstraint

from api.extensions import db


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
