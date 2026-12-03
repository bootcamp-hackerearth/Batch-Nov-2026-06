from datetime import datetime , timezone

import pytest

from models.event_report import EventReport
from models.enums import EventType , SeverityEstimate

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