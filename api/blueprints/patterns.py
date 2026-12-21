
from flask import Blueprint

from api.extensions import db
from api.orm_models import PatternAlertModel


patterns_bp = Blueprint(
    "patterns",
    __name__,
    url_prefix="/api/v1/patterns"
)


@patterns_bp.route("", methods=["GET"])
def get_patterns():

    # 1. Retrieve all pattern alerts
    patterns = db.session.execute(
        db.select(PatternAlertModel).order_by(
            PatternAlertModel.window_end.desc()
        )
    ).scalars().all()

    # 2. Convert database records into JSON-compatible dictionaries
    result = []

    for pattern in patterns:
        result.append({
            "alert_id": str(pattern.alert_id),
            "unit_id": pattern.unit_id,
            "event_type": pattern.event_type,
            "window_start": (
                pattern.window_start.isoformat()
                if pattern.window_start else None
            ),
            "window_end": (
                pattern.window_end.isoformat()
                if pattern.window_end else None
            ),
            "report_ids": pattern.report_ids or [],
            "status": pattern.status
        })

    # 3. Return response
    return {
        "count": len(result),
        "patterns": result
    }, 200
