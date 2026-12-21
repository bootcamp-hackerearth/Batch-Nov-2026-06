
class ApiError(Exception):
    """Base class for all application API errors."""

    status_code = 500
    error_code = "internal_error"

    def __init__(self, message=None):
        self.message = message or "An unexpected error occurred."
        super().__init__(self.message)


# ==============================
# 422 - VALIDATION ERRORS
# ==============================

class InvalidReportError(ApiError):
    status_code = 422
    error_code = "invalid_report"


class NarrativeTooLongError(ApiError):
    status_code = 422
    error_code = "narrative_too_long"


class PatientNameInNarrativeError(ApiError):
    status_code = 422
    error_code = "patient_name_in_narrative"


class PastDueDateError(ApiError):
    status_code = 422
    error_code = "past_due_date"


class ActionNotCompleteError(ApiError):
    status_code = 422
    error_code = "action_not_complete"


class CaseNotClosableError(ApiError):
    status_code = 422
    error_code = "case_not_closable"


class InvalidDateRangeError(ApiError):
    status_code = 422
    error_code = "invalid_date_range"

class InvalidFilterError(ApiError):
    status_code = 422
    error_code = "invalid_filter"

class InvalidActionError(ApiError):
    status_code = 422
    error_code = "invalid_action"


# ==============================
# 403 - AUTHORIZATION ERRORS
# ==============================

class NotActionOwnerError(ApiError):
    status_code = 403
    error_code = "not_action_owner"


class VerifierIsOwnerError(ApiError):
    status_code = 403
    error_code = "verifier_is_owner"


class AccessDeniedError(ApiError):
    status_code = 403
    error_code = "access_denied"


# ==============================
# 409 - CONFLICT ERRORS
# ==============================

class CaseClosedError(ApiError):
    status_code = 409
    error_code = "case_closed"


# ==============================
# FLASK ERROR HANDLERS
# ==============================

def register_error_handlers(app):

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        app.logger.exception("Unexpected error occurred")

        return {
            "error": "internal_server_error",
            "message": "An unexpected server error occurred."
        }, 500

    @app.errorhandler(ApiError)
    def handle_api_error(error):
        return {
            "error": error.error_code,
            "message": error.message
        }, error.status_code

    @app.errorhandler(404)
    def handle_not_found(error):
        return {
            "error": "not_found",
            "message": "The requested resource was not found."
        }, 404

    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        return {
            "error": "method_not_allowed",
            "message": "This HTTP method is not supported for this endpoint."
        }, 405

    @app.errorhandler(500)
    def handle_internal_error(error):
        app.logger.error("Internal server error: %s", error)

        return {
            "error": "internal_server_error",
            "message": "An unexpected server error occurred."
        }, 500


