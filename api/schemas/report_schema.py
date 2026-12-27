from datetime import datetime, timezone

from models import EventType, SeverityEstimate
from intake import ReportValidator, ValidationError
from utilities.utilities import load_name_list


class ReportRequestValidationError(Exception):

    def __init__(self, error, message):
        self.error = error
        self.message = message
        super().__init__(message)


name_list = load_name_list("data/name_list.json")
validator = ReportValidator(name_list)


def validate_report_payload(data):

    if not isinstance(data, dict):
        raise ReportRequestValidationError(
            "invalid_request",
            "Request body must be a valid JSON object."
        )

    required_fields = [
        "event_at",
        "unit_id",
        "event_type",
        "severity_estimate",
        "narrative"
    ]

    missing_fields = [
        field for field in required_fields
        if field not in data
    ]

    if missing_fields:
        raise ReportRequestValidationError(
            "missing_fields",
            f"Missing required fields: {', '.join(missing_fields)}"
        )

    for field in required_fields:
        if not isinstance(data[field], str):
            raise ReportRequestValidationError(
                "invalid_field",
                f"{field} must be a string."
            )

        if not data[field].strip():
            raise ReportRequestValidationError(
                "invalid_field",
                f"{field} cannot be empty."
            )

    try:
        validator.check_narrative(data["narrative"])
    except ValidationError as error:
        raise ReportRequestValidationError(
            "invalid_narrative",
            str(error)
        )

    if "high_alert_medicine_tag" in data:
        if not isinstance(data["high_alert_medicine_tag"], bool):
            raise ReportRequestValidationError(
                "invalid_field",
                "high_alert_medicine_tag must be a boolean."
            )

    high_alert_medicine_tag = data.get(
        "high_alert_medicine_tag", False
    )

    try:
        event_at = datetime.fromisoformat(data["event_at"])

    except ValueError:
        raise ReportRequestValidationError(
            "invalid_event_at",
            "event_at must be a valid ISO 8601 date-time."
        )

    if event_at.tzinfo is None or event_at.utcoffset() is None:
        raise ReportRequestValidationError(
            "invalid_event_at",
            "event_at must include timezone information."
        )

    event_at = event_at.astimezone(timezone.utc)


    if data["event_type"] not in [
        item.value for item in EventType
    ]:
        raise ReportRequestValidationError(
            "invalid_event_type",
            "Invalid event_type."
        )

    if data["severity_estimate"] not in [
        item.value for item in SeverityEstimate
    ]:
        raise ReportRequestValidationError(
            "invalid_severity_estimate",
            "Invalid severity_estimate."
        )

    reporter_ref = data.get("reporter_ref")

    if "reporter_ref" in data:
        if (
            not isinstance(reporter_ref, str)
            or not reporter_ref.strip()
        ):
            raise ReportRequestValidationError(
                "invalid_reporter_ref",
                "reporter_ref must be a non-empty string."
            )

        reporter_ref = reporter_ref.strip()

    return {
        "event_at": event_at,
        "unit_id": data["unit_id"],
        "event_type": EventType(data["event_type"]),
        "severity_estimate": SeverityEstimate(
            data["severity_estimate"]
        ),
        "narrative": data["narrative"],
        "high_alert_medicine_tag": high_alert_medicine_tag,
        "reporter_ref": reporter_ref
    }
