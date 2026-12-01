from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class ReporterIdentity:
    """Follow-up ID of a reporter, stored apart from the report (R-05).
    Only created when the reporter does NOT choose anonymous."""
    report_id: UUID
    reporter_ref: str