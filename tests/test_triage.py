from models import (
    EventReport,
    EventType,
    SeverityEstimate,
    CaseSeverity,
    Priority, 
    Case
)

from triage.rules import TriageRules
from datetime import datetime, timezone
from unittest.mock import MagicMock


def create_sample_report(
    severity: SeverityEstimate,
    event_type: EventType,
    high_alert: bool = False
) -> EventReport:

    return EventReport(
        event_at=datetime.now(timezone.utc),
        unit_id="UNIT001",
        event_type=event_type,
        severity_estimate=severity,
        narrative="Test adverse event",
        high_alert_medicine_tag=high_alert
    )

def test_major_severity_gets_high_priority():
    report = create_sample_report(
        SeverityEstimate.MAJOR,
        EventType.FALL
    )

    triage = TriageRules()
    severity, priority = triage.determine_triage(report)

    assert severity == CaseSeverity.MAJOR
    assert priority == Priority.HIGH

def test_death_severity_gets_high_priority():
    report = create_sample_report(
        SeverityEstimate.DEATH,
        EventType.MEDICATION
    )

    triage = TriageRules()
    severity, priority = triage.determine_triage(report)

    assert severity == CaseSeverity.DEATH
    assert priority == Priority.HIGH

def test_high_alert_medication_gets_high_priority():
    report = create_sample_report(
        SeverityEstimate.MINOR,
        EventType.MEDICATION,
        True
    )

    triage = TriageRules()
    severity, priority = triage.determine_triage(report)

    assert severity == CaseSeverity.MINOR
    assert priority == Priority.HIGH

def test_non_high_alert_medication_gets_standard_priority():
    report = create_sample_report(
        SeverityEstimate.MINOR,
        EventType.MEDICATION,
        False
    )

    triage = TriageRules()
    severity, priority = triage.determine_triage(report)

    assert severity == CaseSeverity.MINOR
    assert priority == Priority.STANDARD

def test_other_events_get_standard_priority():
    report = create_sample_report(
        SeverityEstimate.NO_HARM,
        EventType.EQUIPMENT
    )

    triage = TriageRules()
    severity, priority = triage.determine_triage(report)

    assert severity == CaseSeverity.NONE
    assert priority == Priority.STANDARD

def create_sample_case(
    severity: CaseSeverity,
    priority: Priority = Priority.STANDARD
) -> Case:

    report = create_sample_report(
        SeverityEstimate.MAJOR,
        EventType.FALL
    )

    return Case(
        report_id=report.report_id,
        severity=severity,
        priority=priority
    )

