from flask import Blueprint, request, jsonify

from api.orm_models import CaseORM

from models.enums import CaseStatus, Priority

cases_bp = Blueprint("cases", __name__)


@cases_bp.route("/cases", methods=["GET"])
def get_cases():
    query = CaseORM.query

    status = request.args.get("status")
    priority = request.args.get("priority")

    # status and priority validation
    if status is not None and status not in {item.value for item in CaseStatus}:
        return jsonify({
            "error": "invalid_status",
            "message": "Invalid case status."
        }), 400

    if priority is not None and priority not in {item.value for item in Priority}:
        return jsonify({
            "error": "invalid_priority",
            "message": "Invalid case priority."
        }), 400
    
    if status:
        query = query.filter_by(status=status)

    if priority:
        query = query.filter_by(priority=priority)

    cases = query.all()

    return jsonify([
        {
            "case_id": case.case_id,
            "report_id": case.report_id,
            "severity": case.severity,
            "priority": case.priority,
            "status": case.status,
            "root_cause": case.root_cause,
            "opened_at": case.opened_at.isoformat(),
            "closed_at": (
                case.closed_at.isoformat()
                if case.closed_at else None
            ),
        }
        for case in cases
    ]), 200
