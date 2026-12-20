from api.extensions import db


class CaseORM(db.Model):
    __tablename__ = "case"

    case_id = db.Column(db.CHAR(36), primary_key=True)

    report_id = db.Column(
        db.CHAR(36),
        db.ForeignKey("event_report.report_id"),
        nullable=False,
        unique=True,
    )

    severity = db.Column(db.String(10), nullable=False)

    priority = db.Column(db.String(10), nullable=False)

    status = db.Column(
        db.String(20),
        nullable=False,
        server_default=db.text("'open'")
    )

    root_cause = db.Column(db.JSON, nullable=True)

    opened_at = db.Column(db.DateTime, nullable=False)

    closed_at = db.Column(db.DateTime, nullable=True)

    closing_note = db.Column(db.Text, nullable=True)


    __table_args__ = (
        db.CheckConstraint(
            "severity IN ('none', 'minor', 'major', 'death')",
            name="chk_case_severity",
        ),
        db.CheckConstraint(
            "priority IN ('standard', 'high')",
            name="chk_case_priority",
        ),
        db.CheckConstraint(
            "status IN ('open', 'investigating', 'actions_open', 'verifying', 'closed')",
            name="chk_case_status",
        ),
         db.Index(
            "ix_case_status_priority",
            "status",
            "priority"
        )
    )

   

    report = db.relationship(
        "EventReportORM",
        back_populates="case"
    )

    actions = db.relationship(
        "ActionORM",
        back_populates="case"
    )

    notifications = db.relationship(
        "NotificationORM",
        back_populates="case"
    )