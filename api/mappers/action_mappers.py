from uuid import UUID

from models.action import Action
from models.enums import ActionStatus, ActionType

def action_from_row(row):
    return Action(
        action_id=UUID(row.action_id),
        case_id=UUID(row.case_id),
        description=row.description,
        owner=row.owner,
        due_date=row.due_date,
        status=ActionStatus(row.status),
        action_type=ActionType(row.action_type),
        evidence_note=row.evidence_note,
        verified_by=row.verified_by
    )