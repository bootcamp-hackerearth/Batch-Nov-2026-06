from flask import Blueprint, request, jsonify
from services.case_service import CaseService

cases_bp = Blueprint("cases", __name__, url_prefix="/api/v1") 

case_service = CaseService()


# API 2: Get and filter cases
@cases_bp.route("/cases", methods=["GET"])
def get_cases():
    status = request.args.get("status")
    priority = request.args.get("priority")
    cases = case_service.get_cases(status, priority)
    return jsonify([
        {
            "case_id": case.case_id,
            "report_id": case.report_id,
            "severity": case.severity,
            "priority": case.priority,
            "status": case.status,
            "opened_at": case.opened_at.isoformat() if case.opened_at else None
        }
        for case in cases
    ]), 200


# API: Get complete case details
@cases_bp.route("/cases/<case_id>", methods=["GET"])
def get_case_details(case_id):
    try:
        case, report, actions = case_service.get_case_details(case_id)
        return jsonify({
            "case_id": case.case_id,
            "report_id": case.report_id,
            "severity": case.severity,
            "priority": case.priority,
            "status": case.status,
            "opened_at": case.opened_at.isoformat() if case.opened_at else None,
            "root_cause": case.root_cause,
            "closed_at": case.closed_at.isoformat() if case.closed_at else None,
            "closing_note": case.closing_note,
            "report": {
                "event_at": report.event_at.isoformat() if report and report.event_at else None,
                "unit_id": report.unit_id if report else None,
                "event_type": report.event_type if report else None,
                "severity_estimate": report.severity_estimate if report else None,
                "narrative": report.narrative if report else None,
                "submitted_at": report.submitted_at.isoformat() if report and report.submitted_at else None
            } if report else None,
            "actions": [
                {
                    "action_id": action.action_id,
                    "description": action.description,
                    "owner": action.owner,
                    "due_date": action.due_date.isoformat() if action.due_date else None,
                    "action_type": action.action_type,
                    "status": action.status,
                    "evidence_note": action.evidence_note,
                    "verified_by": action.verified_by
                }
                for action in actions
            ]
        }), 200
    except LookupError as error:
        return jsonify({
            "error": "not_found",
            "message": str(error)
        }), 404

    
# API 3: Update case investigation
@cases_bp.route("/cases/<case_id>/investigation", methods=["POST"])
def update_investigation(case_id):
    data = request.get_json(silent=True)
    try:
        case = case_service.update_investigation(case_id, data)
        return jsonify({
            "message": "Investigation updated successfully.",
            "case_id": case.case_id,
            "root_cause": case.root_cause,
            "status": case.status
        }), 200
    except ValueError as error:
        return jsonify({
            "error": "validation_error",
            "message": str(error)
        }), 422
    except LookupError as error:
        return jsonify({
            "error": "not_found",
            "message": str(error)
        }), 404

    
# API 4: Create a corrective action
@cases_bp.route("/cases/<case_id>/actions", methods=["POST"])
def create_action(case_id):
    data = request.get_json(silent=True)
    try:
        action = case_service.create_action(case_id, data)
        return jsonify({
            "action_id": action.action_id,
            "case_id": action.case_id,
            "description": action.description,
            "owner": action.owner,
            "due_date": action.due_date.isoformat(),
            "action_type": action.action_type,
            "status": action.status
        }), 201
    except ValueError as error:
        return jsonify({
            "error": "validation_error",
            "message": str(error)
        }), 422
    except LookupError as error:
        return jsonify({
            "error": "not_found",
            "message": str(error)
        }), 404

    
# API 7: Close a case
@cases_bp.route("/cases/<case_id>/close", methods=["POST"])
def close_case(case_id):
    data = request.get_json(silent=True)
    try:
        case = case_service.close_case(case_id, data)
        return jsonify({
            "message": "Case closed successfully.",
            "case_id": case.case_id,
            "status": case.status,
            "closing_note": case.closing_note,
            "closed_at": case.closed_at.isoformat()
        }), 200
    except ValueError as error:
        return jsonify({
            "error": "validation_error",
            "message": str(error)
        }), 422
    except LookupError as error:
        return jsonify({
            "error": "not_found",
            "message": str(error)
        }), 404