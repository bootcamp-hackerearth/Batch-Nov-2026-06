from models.enums import AlertStatus


class PatternRequestValidationError(Exception):

    def __init__(self, error, message):
        self.error = error
        self.message = message
        super().__init__(message)


def validate_pattern_filters(status):

    if status and status not in [
        item.value for item in AlertStatus
    ]:
        raise PatternRequestValidationError(
            "invalid_status",
            "Invalid alert status."
        )

    return status
