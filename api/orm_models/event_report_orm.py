from api.extensions import db

class EventReportORM(db.Model):
    __tablename__ = "event_report"

    report_id = db.Column(db.CHAR(36), primary_key=True)

    event_at = db.Column(db.DateTime, nullable=False)

    unit_id = db.Column(db.String(50), nullable=False)

    event_type = db.Column(db.String(20), nullable=False)

    severity_estimate = db.Column(db.String(20), nullable=False)

    narrative = db.Column(db.String(1000), nullable=False)

    submitted_at = db.Column(db.DateTime, nullable=False)

    high_alert_medicine_tag = db.Column(
        db.Boolean,
        nullable=False,
        server_default=db.text("FALSE")
    )

    __table_args__ = (
        db.CheckConstraint(
            "event_type IN ('medication', 'fall', 'procedure', 'equipment', 'other')",
            name="chk_event_type",
        ),
        db.CheckConstraint(
            "severity_estimate IN ('no_harm', 'minor', 'major', 'death')",
            name="chk_severity_estimate",
        ),
        db.CheckConstraint(
            "CHAR_LENGTH(narrative) <= 1000",
            name="chk_narrative_length",
        ),

        db.Index(
            "ix_event_report_unit_type_submitted",
            "unit_id",
            "event_type",
            "submitted_at"
        )
    )

    


    case = db.relationship(
        "CaseORM",
        back_populates="report",
        uselist=False
    )