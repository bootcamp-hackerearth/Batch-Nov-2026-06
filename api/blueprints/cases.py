
from datetime import datetime, timezone

from flask import Blueprint, request, jsonify

from models.enums import CaseStatus, Priority
from exceptions import InvalidFilterError

from api.time_utils import from_db
from api.repositories.case_persistence import CasePersistence


cases_bp = Blueprint("cases", __name__, url_prefix="/api/v1")


@cases_bp.route("/cases", methods=["GET"])
def list_cases():

    # 1. Read filters from URL
    status = request.args.get("status")
    priority = request.args.get("priority")

    # 2. Validate status
    if status is not None:
        try:
            status = CaseStatus(status).value
        except ValueError:
            raise InvalidFilterError(
                f"Invalid case status: {status}"
            )

    # 3. Validate priority
    if priority is not None:
        try:
            priority = Priority(priority).value
        except ValueError:
            raise InvalidFilterError(
                f"Invalid case priority: {priority}"
            )

    # 4. Get current UTC time
    now = datetime.now(timezone.utc)

    # 5. Fetch cases from database
    rows = CasePersistence().list_cases(
        status=status,
        priority=priority
    )

    # 6. Convert database rows into response items
    items = []

    for row in rows:

        opened_at = from_db(row.opened_at)

        if row.status == CaseStatus.CLOSED.value and row.closed_at is not None:
            end_time = from_db(row.closed_at)
        else:
            end_time = now

        age_days = (end_time - opened_at).days

        items.append({
            "case_id": row.case_id,
            "severity": row.severity,
            "status": row.status,
            "age_days": age_days
        })

    # 7. Return JSON response
    return jsonify(items), 200
