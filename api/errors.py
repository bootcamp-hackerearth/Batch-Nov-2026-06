from flask import jsonify
from werkzeug.exceptions import HTTPException


def register_error_handlers(app):

    @app.errorhandler(HTTPException)
    def handle_http_error(error):

        error_messages = {
            400: ("bad_request", "Invalid request."),
            401: ("unauthorized", "Authentication is required."),
            403: ("forbidden", "You do not have permission to perform this action."),
            404: ("not_found", "Requested resource not found."),
            405: ("method_not_allowed", "HTTP method is not allowed."),
            409: ("conflict", "Request conflicts with the current resource state."),
            422: ("unprocessable_entity", "Request validation failed.")
        }

        code, message = error_messages.get(
            error.code,
            ("http_error", error.description)
        )

        return jsonify({
            "error": code,
            "message": message
        }), error.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):

        app.logger.exception("Unexpected application error")

        return jsonify({
            "error": "internal_server_error",
            "message": "An unexpected error occurred."
        }), 500