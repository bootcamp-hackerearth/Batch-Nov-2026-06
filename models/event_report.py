from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4
from models.enums import EventType, SeverityEstimate

def _now() -> datetime:
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class EventReport:
    """Submitted report. Contains no reporter identity (R-05)."""
    event_at: datetime
    unit_id: str
    event_type: EventType
    severity_estimate: SeverityEstimate
    narrative: str
    report_id: UUID = field(default_factory=uuid4)
    submitted_at: datetime = field(default_factory=_now)
    high_alert_medicine_tag:bool=False

