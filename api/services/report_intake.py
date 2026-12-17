
from datetime import datetime, timezone

from intake.exceptions import ValidationError

from models.event_report import EventReport
from models.reporter_identity import ReporterIdentity
from models.enums import EventType, SeverityEstimate


class ReportIntake:

    def __init__(self, validator):
        self.validator = validator

    def submit(self, data, now):

        # 1. Check required fields
        required_fields = [
            "event_at",
            "unit_id",
            "event_type",
            "severity_estimate",
            "narrative"
        ]

        for field in required_fields:
            if field not in data:
                raise ValidationError(
                    f"Missing required field: {field}"
                )

        # 2. Validate narrative
        narrative = self.validator.check_narrative(
            data["narrative"]
        )

        # 3. Convert event date string into datetime
        try:
            event_at = datetime.fromisoformat(
                data["event_at"].replace("Z", "+00:00")
            )
        except (ValueError, AttributeError):
            raise ValidationError(
                "Invalid event_at format. Use ISO 8601."
            )

        # 4. Require timezone information
        if event_at.tzinfo is None:
            raise ValidationError(
                "event_at must include timezone information."
            )

        # Convert event time to UTC
        event_at = event_at.astimezone(timezone.utc)

        # 5. Convert strings into Enum objects
        try:
            event_type = EventType(data["event_type"])
            severity_estimate = SeverityEstimate(
                data["severity_estimate"]
            )
        except (ValueError, TypeError):
            raise ValidationError(
                "Invalid event_type or severity_estimate."
            )

        # 6. Read and validate high-alert tag
        high_alert = data.get(
            "high_alert_medicine_tag", False
        )

        if not isinstance(high_alert, bool):
            raise ValidationError(
                "high_alert_medicine_tag must be true or false."
            )

        # 7. Create EventReport dataclass
        report = EventReport(
            event_at=event_at,
            unit_id=data["unit_id"],
            event_type=event_type,
            severity_estimate=severity_estimate,
            narrative=narrative,
            submitted_at=now,
            high_alert_medicine_tag=high_alert
        )

        # 8. Create ReporterIdentity only if provided
        reporter_ref = data.get("reporter_ref")

        identity = None

        if reporter_ref is not None:
            identity = ReporterIdentity(
                report_id=report.report_id,
                reporter_ref=reporter_ref
            )

        # 9. Return both objects
        return report, identity
