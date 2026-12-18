
from datetime import datetime, timezone

from flask import Blueprint, request, jsonify

from models.enums import CaseStatus, Priority
from exceptions import InvalidFilterError, InvalidInvestigationError

from api.time_utils import from_db
from api.repositories.case_persistence import CasePersistence
from api.services.investigation_service import InvestigationApiService
from api.services.case_close_service import CaseCloseService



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



@cases_bp.route("/cases/<case_id>/investigation", methods=["POST"])
def save_investigation(case_id):

    # 1. Check whether request body is JSON
    if not request.is_json:
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be JSON."
        }), 400

    data = request.get_json()

    # 2. JSON body must be an object
    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "JSON body must be an object."
        }), 400

    # 3. Check whether root_cause exists
    if "root_cause" not in data:
        raise InvalidInvestigationError(
            "root_cause is required."
        )

    root_cause = data["root_cause"]

    # 4. root_cause must be a dictionary
    if not isinstance(root_cause, dict):
        raise InvalidInvestigationError(
            "root_cause must be an object."
        )

    # 5. Check allowed categories
    allowed_keys = {
        "people",
        "process",
        "equipment",
        "environment"
    }

    if not set(root_cause.keys()).issubset(allowed_keys):
        raise InvalidInvestigationError(
            "Invalid root cause category."
        )

    # 6. Every value must be a string or None
    for value in root_cause.values():
        if value is not None and not isinstance(value, str):
            raise InvalidInvestigationError(
                "Root cause values must be strings or null."
            )

    # 7. At least one value must contain non-blank text
    has_description = any(
        isinstance(value, str) and value.strip()
        for value in root_cause.values()
    )

    if not has_description:
        raise InvalidInvestigationError(
            "At least one root cause description is required."
        )

    # 8. Call investigation service
    case = InvestigationApiService().save(
        case_id,
        root_cause
    )

    # 9. Return updated status
    return jsonify({
        "status": case.status.value
    }), 200




@cases_bp.route("/cases/<case_id>/close", methods=["POST"])
def close_case(case_id):

    # 1. Check whether request body is JSON
    if not request.is_json:
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be JSON."
        }), 400

    # 2. Read JSON data
    data = request.get_json()

    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be a JSON object."
        }), 400

    # 3. Get closing note
    closing_note = data.get("closing_note")

    # 4. Call service
    case = CaseCloseService().close(case_id, closing_note)

    # 5. Return response
    return jsonify({
        "status": case.status.value
    }), 200