from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4

from models.enums import CaseSeverity, Priority, CaseStatus


@dataclass
class InvestigationCase:
    report_id: str
    severity: CaseSeverity
    priority: Priority

    case_id: str = field(default_factory=lambda: str(uuid4()))
    status: CaseStatus = CaseStatus.OPEN

    root_cause: dict = field(default_factory=lambda: {
        "people": None,
        "process": None,
        "equipment": None,
        "environment": None
    })

    opened_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    closed_at: datetime | None = None
