
from flask import jsonify

from exceptions import (
    InvalidDateRangeError,
    CaseClosedError,
    CaseNotClosableError,
    OwnerPermissionError,
    InvalidFilterError,
    CaseNotFoundError,
    InvalidInvestigationError,
    InvalidActionError,
    PastDueDateError,
    ActionNotFoundError,
    ActionStateError,
    ActionNotCompleteError,
)

from intake.exceptions import ValidationError


def register_error_handlers(app):

    # Validation errors
    @app.errorhandler(ValidationError)
    def handle_validation_error(error):
        return jsonify({
            "error": "invalid_report",
            "message": error.message
        }), 422

    # Invalid date range
    @app.errorhandler(InvalidDateRangeError)
    def handle_invalid_date_range(error):
        return jsonify({
            "error": "invalid_date_range",
            "message": str(error)
        }), 422

    # Case already closed
    @app.errorhandler(CaseClosedError)
    def handle_case_closed(error):
        return jsonify({
            "error": "case_closed",
            "message": str(error)
        }), 409

    # Case cannot be closed
    @app.errorhandler(CaseNotClosableError)
    def handle_case_not_closable(error):
        return jsonify({
            "error": "case_not_closable",
            "message": str(error)
        }), 422

    @app.errorhandler(ActionNotFoundError)
    def handle_action_not_found(error):
        return jsonify({
            "error": "action_not_found",
            "message": str(error)
        }), 404


    @app.errorhandler(ActionStateError)
    def handle_action_state(error):
        return jsonify({
            "error": "action_state_error",
            "message": str(error)
        }), 409

    @app.errorhandler(ActionNotCompleteError)
    def handle_action_not_complete(error):
        return jsonify({
            "error": "action_not_complete",
            "message": str(error)
        }), 422

    # Owner permission error
    @app.errorhandler(OwnerPermissionError)
    def handle_owner_permission(error):
        return jsonify({
            "error": "access_denied",
            "message": str(error)
        }), 403


    @app.errorhandler(InvalidFilterError)
    def handle_invalid_filter(error):
        return jsonify({
            "error": "invalid_filter",
            "message": str(error)
        }), 422


    
    @app.errorhandler(CaseNotFoundError)
    def handle_case_not_found(error):
        return jsonify({
            "error": "case_not_found",
            "message": str(error)
        }), 404


    @app.errorhandler(InvalidInvestigationError)
    def handle_invalid_investigation(error):
        return jsonify({
            "error": "invalid_investigation",
            "message": str(error)
        }), 422

    @app.errorhandler(InvalidActionError)
    def handle_invalid_action(error):
        return jsonify({
            "error": "invalid_action",
            "message": str(error)
        }), 422

    @app.errorhandler(PastDueDateError)
    def handle_past_due_date(error):
        return jsonify({
            "error": "past_due_date",
            "message": str(error)
        }), 422


        # API endpoint not found
    @app.errorhandler(404)
    def handle_not_found(error):
        return jsonify({
            "error": "not_found",
            "message": "The requested resource was not found."
        }), 404

    # HTTP method not allowed
    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        return jsonify({
            "error": "method_not_allowed",
            "message": "This HTTP method is not allowed for this endpoint."
        }), 405

    # Unexpected errors
    @app.errorhandler(Exception)
    def handle_server_error(error):
        return jsonify({
            "error": "server_error",
            "message": "An unexpected server error occurred."
        }), 500
