from flask import Blueprint, request, jsonify
from sqlalchemy import select

from api.extensions import db
from api.orm_models import PatternAlert
from models.enums import AlertStatus


pattern_bp = Blueprint(
    "patterns",
    __name__,
    url_prefix="/api/v1/patterns"
)

@pattern_bp.route("", methods=["GET"])
def get_patterns():

    status = request.args.get("status")

    query = select(PatternAlert)

    if status:
        if status not in [item.value for item in AlertStatus]:
            return jsonify({
                "error": "invalid_status",
                "message": "Invalid alert status."
            }), 422

        query = query.where(
            PatternAlert.status == AlertStatus(status)
        )

    alerts = db.session.execute(query).scalars().all()

    return jsonify([
        {
            "alert_id": str(alert.alert_id),
            "unit_id": alert.unit_id,
            "event_type": alert.event_type.value,
            "count": len(alert.report_ids)
        }
        for alert in alerts
    ]), 200