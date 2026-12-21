from flask import Blueprint, request

from datetime import datetime, timezone, date
from uuid import UUID, uuid4

from api.extensions import db
from api.orm_models import CaseModel, EventReportModel, ActionModel
from api.errors import InvalidFilterError,  CaseClosedError,  InvalidActionError, PastDueDateError, CaseNotClosableError

from models.enums import CaseStatus, Priority, ActionType, ActionStatus, CaseSeverity
from models.case import Case
from models.action import Action
from cases.closing_rules import ClosingRules

from api.services.case_lifecycle import update_case_status

cases_bp = Blueprint(
    "cases",
    __name__,
    url_prefix="/api/v1/cases",
)


@cases_bp.get("")
def get_cases():

    # 1. Read optional filters from the URL.
    status = request.args.get("status")
    priority = request.args.get("priority")

    # 2. Validate status.
    if status:
        status = status.strip().lower()

        try:
            CaseStatus(status)
        except ValueError:
            raise InvalidFilterError(
                f"Invalid status '{status}'. "
                f"Allowed values: {', '.join(item.value for item in CaseStatus)}"
            )

    # 3. Validate priority.
    if priority:
        priority = priority.strip().lower()

        try:
            Priority(priority)
        except ValueError:
            raise InvalidFilterError(
                f"Invalid priority '{priority}'. "
                f"Allowed values: {', '.join(item.value for item in Priority)}"
            )

    # 4. Build the query.
    query = db.select(
        CaseModel,
        EventReportModel
    ).join(
        EventReportModel,
        CaseModel.report_id == EventReportModel.report_id
    )

    # 5. Apply filters only when supplied.
    if status:
        query = query.where(CaseModel.status == status)

    if priority:
        query = query.where(CaseModel.priority == priority)

    # 6. Execute the query.
    results = db.session.execute(query).all()

    # 7. Convert database records into JSON-friendly dictionaries.
    cases = []

    for case, report in results:
        cases.append({
            "case_id": case.case_id,
            "report_id": case.report_id,
            "status": case.status,
            "severity": case.severity,
            "priority": case.priority,
            "opened_at": (
                case.opened_at.isoformat()
                if case.opened_at else None
            ),
            "event": {
                "unit_id": report.unit_id,
                "event_type": report.event_type,
                "severity_estimate": report.severity_estimate,
                "event_at": (
                    report.event_at.isoformat()
                    if report.event_at else None
                ),
            }
        })

    # 8. Return the list.
    return {
        "count": len(cases),
        "cases": cases
    }, 200

@cases_bp.post("/<string:case_id>/investigation")
def start_investigation(case_id):

    # 1. Find the case using its primary key.
    case = db.session.get(CaseModel, case_id)

    # 2. Check whether the case exists.
    if case is None:
        return {
            "error": "not_found",
            "message": "Case not found."
        }, 404

    # 3. Prevent investigation of closed cases.
    if case.status == CaseStatus.CLOSED.value:
        raise CaseClosedError(
            "A closed case cannot be investigated."
        )

    # 4. Update the case status.
    case.status = CaseStatus.INVESTIGATING.value

    # 5. Save the change.
    try:
        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    # 6. Return the updated status.
    return {
        "case_id": case.case_id,
        "status": case.status
    }, 200


# =====================================
# CREATE ACTION FOR A CASE
# =====================================

@cases_bp.post("/<string:case_id>/actions")
def create_action(case_id):

    # 1. Check that the request contains JSON.
    if not request.is_json:
        raise InvalidActionError("Request body must be JSON.")

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise InvalidActionError("Request body must be a JSON object.")

    # 2. Check required fields.
    required_fields = ["description", "owner", "due_date"]

    missing_fields = [
        field for field in required_fields
        if field not in data
    ]

    if missing_fields:
        raise InvalidActionError(
            f"Missing required fields: {', '.join(missing_fields)}"
        )

    description = data["description"]
    owner = data["owner"]
    due_date_value = data["due_date"]
    action_type_value = data.get("action_type", "other")

    # 3. Validate description and owner.
    if not isinstance(description, str) or not description.strip():
        raise InvalidActionError("description must be a non-empty string.")

    if len(description) > 500:
        raise InvalidActionError(
            "description cannot exceed 500 characters."
        )

    if not isinstance(owner, str) or not owner.strip():
        raise InvalidActionError("owner must be a non-empty string.")

    if len(owner) > 100:
        raise InvalidActionError("owner cannot exceed 100 characters.")

    # 4. Parse the due date.
    if not isinstance(due_date_value, str):
        raise InvalidActionError("due_date must use YYYY-MM-DD format.")

    try:
        due_date = date.fromisoformat(due_date_value)
    except ValueError:
        raise InvalidActionError(
            "Invalid due_date. Use YYYY-MM-DD format."
        )

    # 5. Reject dates in the past.
    if due_date < date.today():
        raise PastDueDateError("The due date cannot be in the past.")

    # 6. Validate action type.
    if not isinstance(action_type_value, str):
        raise InvalidActionError("action_type must be a string.")

    try:
        action_type = ActionType(action_type_value)
    except ValueError:
        raise InvalidActionError(
            "Invalid action_type. Allowed values: "
            + ", ".join(item.value for item in ActionType)
        )

    # 7. Find the case.
    case = db.session.get(CaseModel, case_id)

    if case is None:
        return {
            "error": "not_found",
            "message": "Case not found."
        }, 404

    # 8. Do not allow actions on closed cases.
    if case.status == CaseStatus.CLOSED.value:
        raise CaseClosedError(
            "Cannot create an action for a closed case."
        )

    # 9. Create the action record.
    action = ActionModel(
        case_id=case.case_id,
        description=description.strip(),
        owner=owner.strip(),
        due_date=due_date,
        action_type=action_type.value,
        status="open",
    )

    # 10. Save to MySQL.
    try:
        db.session.add(action)
        update_case_status(case_id)
        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    # 11. Return the created action ID.
    return {
        "action_id": action.action_id
    }, 201


@cases_bp.route("/<case_id>/close", methods=["POST"])
def close_case(case_id):

    # 1. Validate case ID
    try:
        case_uuid = UUID(case_id)
    except ValueError:
        return {
            "error": "invalid_case_id",
            "message": "Case ID must be a valid UUID."
        }, 422

    # 2. Validate request body
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        raise CaseNotClosableError(
            "A valid JSON request body is required."
        )

    closing_note = data.get("closing_note")

    if not isinstance(closing_note, str) or not closing_note.strip():
        raise CaseNotClosableError(
            "Closing note cannot be blank."
        )

    # 3. Retrieve case
    case_model = db.session.get(CaseModel, str(case_uuid))

    if case_model is None:
        return {
            "error": "case_not_found",
            "message": "Case not found."
        }, 404

    # 4. Retrieve actions
    action_models = db.session.execute(
        db.select(ActionModel).where(
            ActionModel.case_id == case_model.case_id
        )
    ).scalars().all()

    # 5. Convert ORM case into Sprint 1 Case dataclass
    case = Case(
        report_id=UUID(str(case_model.report_id)),
        severity=CaseSeverity(case_model.severity),
        priority=Priority(case_model.priority),
        case_id=UUID(str(case_model.case_id)),
        status=CaseStatus(case_model.status),
        root_cause=case_model.root_cause,
        opened_at=case_model.opened_at,
        closed_at=case_model.closed_at,
        closing_note=case_model.closing_note
    )

    # 6. Convert ORM actions into Sprint 1 Action dataclasses
    actions = [
        Action(
            case_id=UUID(str(a.case_id)),
            description=a.description,
            owner=a.owner,
            due_date=a.due_date,
            action_id=UUID(str(a.action_id)),
            status=ActionStatus(a.status),
            action_type=ActionType(a.action_type),
            evidence_note=a.evidence_note,
            verified_by=a.verified_by
        )
        for a in action_models
    ]

    # 7. Apply existing Sprint 1 closing rules
    closing_rules = ClosingRules()

    try:
        updated_case = closing_rules.close_case(
            case,
            actions,
            closing_note=closing_note,
            now=datetime.now(timezone.utc).replace(tzinfo=None)
        )

        # 8. Copy updated dataclass fields to ORM model
        case_model.status = updated_case.status.value
        case_model.closing_note = updated_case.closing_note
        case_model.closed_at = updated_case.closed_at

        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    # 9. Return response
    return {
        "case_id": str(case_model.case_id),
        "status": case_model.status
    }, 200
