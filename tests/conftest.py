import pytest
from datetime import datetime, timezone

from cases.case import CaseManager
from cases.investigation import InvestigationManager
from models.case import Case
from models.enums import CaseSeverity, Priority, EventType, SeverityEstimate
from models.event_report import EventReport


@pytest.fixture
def manager():
    return CaseManager()

@pytest.fixture
def investigation_manager(manager):
    return InvestigationManager(manager)

@pytest.fixture
def report():
    return EventReport(
        event_at=datetime.now(timezone.utc),
        unit_id="UNIT-01",
        event_type=EventType.MEDICATION,
        severity_estimate=SeverityEstimate.MINOR,
        narrative="Wrong medication administered."
    )

@pytest.fixture
def case(manager, report):
    return manager.create_case(
        report,
        CaseSeverity.MINOR,
        Priority.STANDARD
    )
