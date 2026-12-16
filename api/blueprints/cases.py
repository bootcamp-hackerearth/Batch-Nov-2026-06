from flask import Blueprint, request, jsonify
from uuid import UUID
from api.orm_models import CaseORM
from api.extensions import db
from models.enums import CaseStatus, Priority
from datetime import datetime, timezone
from sqlalchemy.exc import SQLAlchemyError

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



@cases_bp.route("/cases/<case_id>/investigation", methods=["PATCH"])
def update_investigation(case_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "A valid JSON object is required."
        }), 400

    category = data.get("category")
    detail = data.get("detail")

    valid_categories = ("people", "process", "equipment", "environment")

    if category not in valid_categories:
        return jsonify({
            "error": "invalid_category",
            "message": "Invalid root cause category."
        }), 400

    if not isinstance(detail, str) or not detail.strip():
        return jsonify({
            "error": "invalid_detail",
            "message": "Investigation detail must be a non-empty string."
        }), 400

    try:
        UUID(case_id)
    except ValueError:
        return jsonify({
            "error": "invalid_case_id",
            "message": "Invalid case ID format."
        }), 400
    
    case = db.session.get(CaseORM, case_id)

    if case is None:
        return jsonify({
            "error": "case_not_found",
            "message": "Investigation case not found."
        }), 404

    if case.status == CaseStatus.CLOSED.value:
        return jsonify({
            "error": "case_closed",
            "message": "A closed case cannot be modified."
        }), 409

    root_cause = dict(case.root_cause)
    root_cause[category] = detail.strip()
    case.root_cause = root_cause

    if case.status == CaseStatus.OPEN.value:
        case.status = CaseStatus.INVESTIGATING.value

    db.session.commit()

    return jsonify({
        "status": case.status
    }), 200


@cases_bp.route("/cases/<case_id>/close", methods=["POST"])
def close_case(case_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "A valid JSON object is required."
        }), 400

    closing_note = data.get("closing_note")

    if not isinstance(closing_note, str) or not closing_note.strip():
        return jsonify({
            "error": "invalid_closing_note",
            "message": "Closing note must be a non-empty string."
        }), 400

    try:
        UUID(case_id)
    except ValueError:
        return jsonify({
            "error": "invalid_case_id",
            "message": "Invalid case ID format."
        }), 400

    case = db.session.get(CaseORM, case_id)

    if case is None:
        return jsonify({
            "error": "case_not_found",
            "message": "Investigation case not found."
        }), 404

    if case.status == CaseStatus.CLOSED.value:
        return jsonify({
            "error": "case_closed",
            "message": "Case is already closed."
        }), 409

    if case.status != CaseStatus.VERIFYING.value:
        return jsonify({
            "error": "case_not_closable",
            "message": "Case must be in verifying status."
        }), 422

    actions = case.actions

    if not actions:
        return jsonify({
            "error": "case_not_closable",
            "message": "Case must have at least one action."
        }), 422

    if any(action.status != "verified" for action in actions):
        return jsonify({
            "error": "case_not_closable",
            "message": "All actions must be verified."
        }), 422

    try:
        case.closing_note = closing_note.strip()
        case.closed_at = datetime.now(timezone.utc)
        case.status = CaseStatus.CLOSED.value

        db.session.commit()

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({
            "error": "case_closure_failed",
            "message": "Failed to close case."
        }), 500

    return jsonify({
        "status": case.status
    }), 200
