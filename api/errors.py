
import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException
from exceptions import InvalidDateRangeError
from intake.exceptions import ValidationError

logger = logging.getLogger(__name__)


class APIError(Exception):

    def __init__(self, message, status_code, error_code):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code


class InvalidRequestError(APIError):

    def __init__(self, message):
        super().__init__(
            message,
            status_code=400,
            error_code="invalid_request",
        )


class UnsupportedMediaTypeError(APIError):

    def __init__(self, message):
        super().__init__(
            message,
            status_code=415,
            error_code="unsupported_media_type",
        )

class APIValidationError(APIError):

    def __init__(self, message):
        super().__init__(
            message,
            status_code=422,
            error_code="validation_error",
        )

class ResourceNotFoundError(APIError):

    def __init__(self, message):
        super().__init__(
            message,
            status_code=404,
            error_code="resource_not_found",
        )

class ResourceConflictError(APIError):

    def __init__(self, message):
        super().__init__(
            message,
            status_code=409,
            error_code="resource_conflict",
        )

class APIPermissionError(APIError):

    def __init__(self, message):
        super().__init__(
            message,
            status_code=403,
            error_code="permission_denied",
        )

class DataIntegrityError(APIError):

    def __init__(self, message):
        super().__init__(
            message,
            status_code=500,
            error_code="data_integrity_error",
        )


def register_error_handlers(app):

    @app.errorhandler(APIError)
    def handle_api_error(error):
        return jsonify({
            "error": error.error_code,
            "message": error.message,
        }), error.status_code

    @app.errorhandler(ValidationError)
    def handle_validation_error(error):
        return jsonify({
            "error": "validation_error",
            "message": error.message,
        }), 422

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        return jsonify({
            "error": error.name.lower().replace(" ", "_"),
            "message": error.description,
        }), error.code

    @app.errorhandler(InvalidDateRangeError)
    def handle_invalid_date_range(error):
        return jsonify({
            "error": "invalid_date_range",
            "message": str(error),
        }), 400
    
    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        logger.exception("Unexpected application error: %s", error)

        return jsonify({
            "error": "internal_server_error",
            "message": "An unexpected error occurred.",
        }), 500
