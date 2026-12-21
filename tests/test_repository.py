import json
import pytest

from datetime import date, datetime, timezone
from uuid import uuid4

from repositories.repository import Repository

from models.action import Action
from models.enums import (
    ActionStatus,
    ActionType,
    EventType,
    SeverityEstimate,
    AlertStatus
)
from models.event_report import EventReport
from models.pattern_alert import PatternAlert
from models.case import Case
from models.enums import CaseSeverity, CaseStatus, Priority


# ---------------------------------------
# FIXTURE: Temporary repository
# ---------------------------------------

@pytest.fixture
def repository(tmp_path):

    repo = Repository()

    repo.actions_file = tmp_path / "actions.json"
    repo.cases_file = tmp_path / "cases.json"
    repo.reports_file = tmp_path / "reports.json"
    repo.pattern_alerts_file = tmp_path / "pattern_alerts.json"

    return repo


# ---------------------------------------
# ACTION TESTS
# ---------------------------------------

def test_load_actions_when_file_does_not_exist(repository):

    actions = repository.load_actions()

    assert actions == []


def test_save_and_load_actions(repository):

    action = Action(
        case_id=uuid4(),
        description="Introduce double verification",
        owner="EMP001",
        due_date=date(2026, 12, 15),
        action_type=ActionType.SYSTEM_CHANGE
    )

    repository.save_actions([action])

    loaded_actions = repository.load_actions()

    assert len(loaded_actions) == 1
    assert loaded_actions[0].action_id == action.action_id
    assert loaded_actions[0].case_id == action.case_id
    assert loaded_actions[0].description == action.description
    assert loaded_actions[0].owner == action.owner
    assert loaded_actions[0].due_date == action.due_date
    assert loaded_actions[0].status is ActionStatus.OPEN
    assert loaded_actions[0].action_type is ActionType.SYSTEM_CHANGE

    saved_data = json.loads(repository.actions_file.read_text())
    assert saved_data[0]["action_type"] == ActionType.SYSTEM_CHANGE.value
    assert "type" not in saved_data[0]
def test_load_reports_when_file_does_not_exist(repository):

    assert repository.load_reports() == []


def test_get_action(repository):

    action = Action(
        case_id=uuid4(),
        description="Replace faulty equipment",
        owner="EMP002",
        due_date=date(2026, 12, 20)
    )

    repository.save_actions([action])

    result = repository.get_action(action.action_id)

    assert result is not None
    assert result.action_id == action.action_id


def test_get_action_not_found(repository):

    result = repository.get_action(uuid4())

    assert result is None


# ---------------------------------------
# REPORT TESTS
# ---------------------------------------

def test_load_reports(repository):

    report_id = uuid4()

    report_data = [
        {
            "report_id": str(report_id),
            "event_at": "2026-12-02T17:48:25.873015+00:00",
            "unit_id": "4",
            "event_type": "fall",
            "severity_estimate": "minor",
            "narrative": "Patient slipped near the corridor.",
            "submitted_at": "2026-12-02T18:00:00+00:00",
            "high_alert_medicine_tag": False
        }
    ]

    with open(repository.reports_file, "w") as file:
        json.dump(report_data, file)

    reports = repository.load_reports()

    assert len(reports) == 1
    assert reports[0].report_id == report_id
    assert reports[0].unit_id == "4"
    assert reports[0].event_type == EventType.FALL
    assert reports[0].severity_estimate == SeverityEstimate.MINOR
    assert isinstance(reports[0].event_at, datetime)


# ---------------------------------------
# PATTERN ALERT TESTS
# ---------------------------------------

def test_load_pattern_alerts_when_file_does_not_exist(repository):

    alerts = repository.load_pattern_alerts()

    assert alerts == []


def test_save_and_load_pattern_alerts(repository):

    alert = PatternAlert(
        alert_id=uuid4(),
        unit_id="4",
        event_type=EventType.FALL,
        window_start=date(2026, 11, 15),
        window_end=date(2026, 12, 2),
        report_ids=[uuid4(), uuid4(), uuid4()],
        status=AlertStatus.NEW
    )

    repository.save_pattern_alerts([alert])

    loaded_alerts = repository.load_pattern_alerts()

    assert len(loaded_alerts) == 1
    assert loaded_alerts[0].alert_id == alert.alert_id
    assert loaded_alerts[0].unit_id == alert.unit_id
    assert loaded_alerts[0].event_type == alert.event_type
    assert loaded_alerts[0].window_start == alert.window_start
    assert loaded_alerts[0].window_end == alert.window_end
    assert loaded_alerts[0].report_ids == alert.report_ids
    assert loaded_alerts[0].status == AlertStatus.NEW


def test_save_and_load_cases(repository):

    case = Case(
        report_id=uuid4(),
        severity=CaseSeverity.MAJOR,
        priority=Priority.HIGH,
        status=CaseStatus.INVESTIGATING
    )

    repository.save_cases([case])

    loaded_cases = repository.load_cases()

    assert len(loaded_cases) == 1
    assert loaded_cases[0].case_id == case.case_id
    assert loaded_cases[0].report_id == case.report_id
    assert loaded_cases[0].severity == case.severity
    assert loaded_cases[0].priority == case.priority
    assert loaded_cases[0].status == case.status
    assert loaded_cases[0].opened_at == case.opened_at