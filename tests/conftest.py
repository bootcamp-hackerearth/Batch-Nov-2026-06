from datetime import datetime , timezone , date
from uuid import UUID, uuid4
import pytest

from models.event_report import EventReport
from cases.investigation import InvestigationManager
from cases.case import CaseManager
from models.case import Case
from models.action import Action
from models.enums import EventType , SeverityEstimate , CaseSeverity,Priority

@pytest.fixture
def make_report():
    def _make_report(unit_id="unit-1",event_type=EventType.FALL,event_at = None):
        if event_at is None:
            event_at = datetime.now(timezone.utc)
        return EventReport(
            event_at=event_at,
            unit_id=unit_id,
            event_type=event_type,
            severity_estimate=SeverityEstimate.MINOR,
            narrative="Test report",
        )
    return _make_report

@pytest.fixture
def make_case():
    def _make_case(**kwargs):
        defaults = {
            "report_id": uuid4(),
            "severity": CaseSeverity.MINOR,
            "priority": Priority.STANDARD,
        }
        defaults.update(kwargs)
        return Case(**defaults)

    return _make_case

@pytest.fixture
def make_action():
    def _make_action(**kwargs):
        defaults = {
            "case_id": uuid4(),
            "description": "Review medication procedure",
            "owner": "Nurse A",
            "due_date": date(2026, 12, 10),
        }
        defaults.update(kwargs)
        return Action(**defaults)

    return _make_action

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

