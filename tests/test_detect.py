import json

from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID, uuid4

import pytest

from models.enums import AlertStatus, EventType, SeverityEstimate
from models.event_report import EventReport
from patterns.detect import PatternDetectionService
from repositories.repository import Repository


@pytest.fixture
def repository(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return Repository()


def make_report(day, unit_id="4", event_type=EventType.FALL):
    submitted_at = datetime(2026, 12, day, 12, tzinfo=timezone.utc)
    return EventReport(
        event_at=submitted_at,
        unit_id=unit_id,
        event_type=event_type,
        severity_estimate=SeverityEstimate.MINOR,
        narrative="Synthetic test report",
        report_id=uuid4(),
        submitted_at=submitted_at,
    )


def write_reports(repository, reports):
    repository.reports_file.write_text(
        json.dumps(
            [
                {
                    "report_id": str(report.report_id),
                    "event_at": report.event_at.isoformat(),
                    "unit_id": report.unit_id,
                    "event_type": report.event_type.value,
                    "severity_estimate": report.severity_estimate.value,
                    "narrative": report.narrative,
                    "submitted_at": report.submitted_at.isoformat(),
                    "high_alert_medicine_tag": report.high_alert_medicine_tag,
                }
                for report in reports
            ]
        ),
        encoding="utf-8",
    )


def test_detect_patterns_requires_three_reports_in_same_group(repository):
    reports = [
        make_report(1),
        make_report(10),
        make_report(20, unit_id="5"),
    ]
    write_reports(repository, reports)

    alerts = PatternDetectionService(repository).detect_patterns()

    assert alerts == []
    assert repository.load_pattern_alerts() == []


def test_detect_patterns_from_mock_json_fixture(repository):
    fixture_path = (
        Path(__file__).parent
        / "fixtures"
        / "pattern_detection_reports.json"
    )
    repository.reports_file.write_text(
        fixture_path.read_text(encoding="utf-8"),
        encoding="utf-8",
    )

    alerts = PatternDetectionService(repository).detect_patterns()

    assert len(alerts) == 1
    assert alerts[0].unit_id == "4"
    assert alerts[0].event_type == EventType.FALL
    assert set(alerts[0].report_ids) == {
        UUID("10000000-0000-4000-8000-000000000001"),
        UUID("10000000-0000-4000-8000-000000000002"),
        UUID("10000000-0000-4000-8000-000000000003"),
    }


def test_detect_patterns_creates_one_alert_for_recurring_reports(repository):
    reports = [make_report(1), make_report(10), make_report(20)]
    write_reports(repository, reports)
    service = PatternDetectionService(repository)

    alerts = service.detect_patterns()

    assert len(alerts) == 1
    assert alerts[0].unit_id == "4"
    assert alerts[0].event_type == EventType.FALL
    assert set(alerts[0].report_ids) == {report.report_id for report in reports}


def test_detect_patterns_does_not_duplicate_alert_or_report_ids(repository):
    reports = [make_report(1), make_report(10), make_report(20)]
    write_reports(repository, reports)
    service = PatternDetectionService(repository)

    service.detect_patterns()
    alerts = service.detect_patterns()

    assert len(alerts) == 1
    assert len(alerts[0].report_ids) == len(set(alerts[0].report_ids)) == 3


def test_review_and_link_alert_update_persisted_status(repository):
    reports = [make_report(1), make_report(10), make_report(20)]
    write_reports(repository, reports)
    service = PatternDetectionService(repository)
    alert = service.detect_patterns()[0]

    assert service.review_alert(alert.alert_id).status == AlertStatus.REVIEWED
    assert repository.load_pattern_alerts()[0].status == AlertStatus.REVIEWED
    assert service.link_alert(alert.alert_id).status == AlertStatus.LINKED
    assert repository.load_pattern_alerts()[0].status == AlertStatus.LINKED

    with pytest.raises(ValueError, match="Pattern alert not found"):
        service.get_alert(uuid4())
