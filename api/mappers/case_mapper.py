
from uuid import UUID

from models.case import Case
from models.enums import CaseSeverity, Priority, CaseStatus

from api.time_utils import from_db


def case_from_row(row):
    return Case(
        case_id=UUID(row.case_id),
        report_id=UUID(row.report_id),
        severity=CaseSeverity(row.severity),
        priority=Priority(row.priority),
        status=CaseStatus(row.status),
        root_cause=dict(row.root_cause or {}),
        opened_at=from_db(row.opened_at),
        closed_at=from_db(row.closed_at),
        closing_note=row.closing_note
    )
