
from dataclasses import dataclass, field
from datetime import date
from typing import Optional
from uuid import UUID, uuid4

from models.enums import ActionStatus, ActionType


@dataclass
class Action:
    # Unique identifiers
    case_id: UUID
    description: str
    owner: str
    due_date: date

    # Automatically generated fields
    action_id: UUID = field(default_factory=uuid4)

    # Action details
    status: ActionStatus = ActionStatus.OPEN
    action_type: ActionType = ActionType.OTHER

    # Completion and verification details
    evidence_note: Optional[str] = None
    verified_by: Optional[str] = None
