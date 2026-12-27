from datetime import date

from models.enums import ActionType


class ActionRequestValidationError(Exception):

    def __init__(self, error, message):
        self.error = error
        self.message = message
        super().__init__(message)


def validate_add_action_payload(data):

    if not isinstance(data, dict):
        raise ActionRequestValidationError(
            "invalid_request",
            "Request body must be a valid JSON object."
        )

    required_fields = [
        "description",
        "owner",
        "due_date",
        "type"
    ]

    missing_fields = [
        field for field in required_fields
        if field not in data
    ]

    if missing_fields:
        raise ActionRequestValidationError(
            "missing_fields",
            f"Missing required fields: {', '.join(missing_fields)}"
        )

    for field in ("description", "owner"):

        if not isinstance(data[field], str) or not data[field].strip():
            raise ActionRequestValidationError(
                "invalid_field",
                f"{field} must be a non-empty string."
            )

    if (
        not isinstance(data["due_date"], str)
        or not data["due_date"].strip()
    ):
        raise ActionRequestValidationError(
            "invalid_due_date",
            "due_date must be a non-empty string in YYYY-MM-DD format."
        )

    try:
        due_date = date.fromisoformat(data["due_date"])
    except (ValueError, TypeError):
        raise ActionRequestValidationError(
            "invalid_due_date",
            "due_date must be in YYYY-MM-DD format."
        )

    if due_date < date.today():
        raise ActionRequestValidationError(
            "invalid_due_date",
            "due_date cannot be in the past."
        )

    action_type = data["type"]

    if (
        not isinstance(action_type, str)
        or action_type not in [item.value for item in ActionType]
    ):
        raise ActionRequestValidationError(
            "invalid_action_type",
            "Invalid action type."
        )

    return {
        "description": data["description"].strip(),
        "owner": data["owner"].strip(),
        "due_date": due_date,
        "action_type": ActionType(action_type)
    }


def validate_complete_action_payload(data):

    if not isinstance(data, dict):
        raise ActionRequestValidationError(
            "invalid_request",
            "Request body must be a valid JSON object."
        )

    required_fields = ["owner", "evidence_note"]

    missing_fields = [
        field for field in required_fields
        if field not in data
    ]

    if missing_fields:
        raise ActionRequestValidationError(
            "missing_fields",
            f"Missing required fields: {', '.join(missing_fields)}"
        )

    for field in ("owner", "evidence_note"):

        if not isinstance(data[field], str) or not data[field].strip():
            raise ActionRequestValidationError(
                "invalid_field",
                f"{field} must be a non-empty string."
            )

    return {
        "owner": data["owner"].strip(),
        "evidence_note": data["evidence_note"].strip()
    }


def validate_verify_action_payload(data):

    if not isinstance(data, dict):
        raise ActionRequestValidationError(
            "invalid_request",
            "Request body must be a valid JSON object."
        )

    if "verifier_id" not in data:
        raise ActionRequestValidationError(
            "missing_fields",
            "Missing required field: verifier_id"
        )

    verifier_id = data["verifier_id"]

    if not isinstance(verifier_id, str) or not verifier_id.strip():
        raise ActionRequestValidationError(
            "invalid_field",
            "verifier_id must be a non-empty string."
        )

    return {
        "verifier_id": verifier_id.strip()
    }
