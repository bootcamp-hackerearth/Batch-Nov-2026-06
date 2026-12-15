
from api.extensions import db


class ActionORM(db.Model):
    __tablename__ = "action"

    action_id = db.Column(db.CHAR(36), primary_key=True)

    case_id = db.Column(
        db.CHAR(36),
        db.ForeignKey("case.case_id"),
        nullable=False
    )

    description = db.Column(db.Text, nullable=False)

    owner = db.Column(db.String(100), nullable=False)

    due_date = db.Column(db.Date, nullable=False)

    status = db.Column(
        db.String(20),
        nullable=False,
        server_default=db.text("'open'")
    )

    action_type = db.Column(db.String(20), nullable=False)

    evidence_note = db.Column(db.Text, nullable=True)

    verified_by = db.Column(db.String(100), nullable=True)

    __table_args__ = (
        db.CheckConstraint(
            "status IN ('open', 'complete', 'verified')",
            name="chk_action_status",
        ),
        db.CheckConstraint(
            "action_type IN ('system_change', 'training', 'other')",
            name="chk_action_type",
        ),
    )

    case = db.relationship(
        "CaseORM",
        back_populates="actions"
    )
