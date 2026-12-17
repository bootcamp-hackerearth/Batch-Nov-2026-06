from flask import Blueprint, request, jsonify
from api.services.case_service import CaseService

from uuid import UUID
from api.orm_models import CaseORM
from api.extensions import db
from models.enums import CaseStatus, Priority
from datetime import datetime, timezone
from sqlalchemy.exc import SQLAlchemyError

cases_bp = Blueprint("cases", __name__)

case_service = CaseService()

@cases_bp.route("/cases", methods=["GET"])
def get_cases():
    status = request.args.get("status")
    priority = request.args.get("priority")

    try:
        cases = case_service.get_cases(
            status=status,
            priority=priority,
        )

        return jsonify(cases), 200

    except ValueError as error:
        message = str(error)

        if message == "Invalid case status.":
            return jsonify({
                "error": "invalid_status",
                "message": message,
            }), 400

        if message == "Invalid case priority.":
            return jsonify({
                "error": "invalid_priority",
                "message": message,
            }), 400

        raise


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

    try:
        UUID(case_id)
    except ValueError:
        return jsonify({
            "error": "invalid_case_id",
            "message": "Invalid case ID format."
        }), 400

    try:
        status = case_service.update_investigation(
            case_id=case_id,
            category=category,
            detail=detail,
        )

        return jsonify({"status": status}), 200

    except ValueError as error:
        message = str(error)

        if message == "Invalid root cause category.":
            return jsonify({
                "error": "invalid_category",
                "message": message,
            }), 400

        if message == "Investigation detail must be a non-empty string.":
            return jsonify({
                "error": "invalid_detail",
                "message": message,
            }), 400

        raise

    except LookupError as error:
        return jsonify({
            "error": "case_not_found",
            "message": str(error),
        }), 404

    except PermissionError as error:
        return jsonify({
            "error": "case_closed",
            "message": str(error),
        }), 409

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
