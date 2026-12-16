from flask import jsonify


def register_error_handlers(app):

    @app.errorhandler(500)
    def internal_server_error(error):
        return jsonify({
            "error": "internal_server_error",
            "message": "An unexpected error occurred."
        }), 500