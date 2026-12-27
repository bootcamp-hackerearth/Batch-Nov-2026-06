from models import CaseStatus, Priority


class CaseRequestValidationError(Exception):

    def __init__(self, error, message):
        self.error = error
        self.message = message
        super().__init__(message)


def validate_case_filters(status, priority):

    if status and status not in [
        item.value for item in CaseStatus
    ]:
        raise CaseRequestValidationError(
            "invalid_status",
            "Invalid case status."
        )

    if priority and priority not in [
        item.value for item in Priority
    ]:
        raise CaseRequestValidationError(
            "invalid_priority",
            "Invalid case priority."
        )


def validate_investigation_payload(data):

    if not isinstance(data, dict):
        raise CaseRequestValidationError(
            "invalid_request",
            "Request body must be a valid JSON object."
        )

    root_cause = data.get("root_cause")

    if not isinstance(root_cause, dict):
        raise CaseRequestValidationError(
            "invalid_root_cause",
            "root_cause must be a JSON object."
        )

    if not root_cause:
        raise CaseRequestValidationError(
            "empty_root_cause",
            "At least one root-cause category must be provided."
        )

    allowed_categories = {
        "people",
        "process",
        "equipment",
        "environment"
    }

    invalid_categories = set(root_cause.keys()) - allowed_categories

    if invalid_categories:
        raise CaseRequestValidationError(
            "invalid_root_cause_category",
            f"Invalid categories: {', '.join(sorted(invalid_categories))}"
        )

    for category, value in root_cause.items():

        if not isinstance(value, str) or not value.strip():
            raise CaseRequestValidationError(
                "invalid_root_cause_value",
                f"{category} must be a non-empty string."
            )

    return {
        "root_cause": {
            category: value.strip()
            for category, value in root_cause.items()
        }
    }


def validate_close_payload(data):

    if not isinstance(data, dict):
        raise CaseRequestValidationError(
            "invalid_request",
            "Request body must be a valid JSON object."
        )

    closing_note = data.get("closing_note")

    if (
        not isinstance(closing_note, str)
        or not closing_note.strip()
    ):
        raise CaseRequestValidationError(
            "invalid_closing_note",
            "closing_note must be a non-empty string."
        )

    return {
        "closing_note": closing_note.strip()
    }
