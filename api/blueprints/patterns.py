
from flask import Blueprint, jsonify, request

from models.enums import AlertStatus
from exceptions import InvalidFilterError
from api.repositories.pattern_persistence import PatternPersistence


patterns_bp = Blueprint(
    "patterns",
    __name__,
    url_prefix="/api/v1"
)


@patterns_bp.route("/patterns", methods=["GET"])
def get_patterns():

    # 1. Read optional status filter from URL
    status_value = request.args.get("status")

    # 2. Validate status if provided
    status = None

    if status_value is not None:
        try:
            status = AlertStatus(status_value)
        except ValueError:
            raise InvalidFilterError(
                "Invalid status. Use new, reviewed, or linked."
            )

    # 3. Fetch alerts from database
    persistence = PatternPersistence()
    alerts = persistence.list_alerts(status)

    # 4. Prepare API response
    result = []

    for alert in alerts:
        result.append({
            "alert_id": alert.alert_id,
            "unit_id": alert.unit_id,
            "event_type": alert.event_type,
            "count": len(alert.report_ids)
        })

    # 5. Return JSON response
    return jsonify(result), 200
