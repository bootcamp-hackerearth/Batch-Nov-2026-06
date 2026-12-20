
from flask import Blueprint, jsonify

from api.orm_models import PatternAlertRecord


patterns_bp = Blueprint("patterns", __name__, url_prefix="/api/v1")


# API 8: View pattern alerts
@patterns_bp.route("/patterns", methods=["GET"])
def get_patterns():

    alerts = PatternAlertRecord.query.all()

    return jsonify([
        {
            "alert_id": alert.alert_id,
            "unit_id": alert.unit_id,
            "event_type": alert.event_type,
            "window_start": alert.window_start.isoformat(),
            "window_end": alert.window_end.isoformat(),
            "report_ids": alert.report_ids,
            "status": alert.status
        }
        for alert in alerts
    ]), 200
