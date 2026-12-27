from flask import Blueprint, request, jsonify

from api.schemas.pattern_schema import (
    validate_pattern_filters,
    PatternRequestValidationError
)
from api.services.pattern_service import PatternService


pattern_bp = Blueprint(
    "patterns",
    __name__,
    url_prefix="/api/v1/patterns"
)

pattern_service = PatternService()


@pattern_bp.route("", methods=["GET"])
def get_patterns():

    status = request.args.get("status")

    # 1. Validate request parameters
    try:
        validated_status = validate_pattern_filters(status)

    except PatternRequestValidationError as error:
        return jsonify({
            "error": error.error,
            "message": error.message
        }), 422

    # 2. Retrieve pattern alerts
    alerts = pattern_service.get_patterns(validated_status)

    # 3. Return response
    return jsonify(alerts), 200