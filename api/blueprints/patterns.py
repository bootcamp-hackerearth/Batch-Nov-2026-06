from flask import Blueprint, jsonify
from api.services.pattern_service import PatternService

patterns_bp = Blueprint("patterns", __name__)

pattern_service = PatternService()


@patterns_bp.route("/patterns", methods=["GET"])
def get_patterns():
    try:
        alerts = pattern_service.get_all_alerts()
        return jsonify(alerts), 200

    except Exception:
        return jsonify({
            "error": "pattern_retrieval_failed",
            "message": "Failed to retrieve pattern alerts."
        }), 500
