from dataclasses import dataclass, field
from datetime import date
from uuid import UUID, uuid4

from models.enums import AlertStatus, EventType


@dataclass(kw_only=True)
class PatternAlert:
    alert_id: UUID = field(default_factory=uuid4)
    unit_id: str
    event_type: EventType
    window_start: date
    window_end: date
    report_ids: list[UUID]
    status: AlertStatus = AlertStatus.NEW