import pytest

from datetime import date, timedelta
from uuid import uuid4

from cases.action_service import ActionService
from models.action import Action
from models.case import Case
from models.enums import (
    ActionStatus,
    ActionType,
    CaseSeverity,
    CaseStatus,
    Priority,
)
from repositories.repository import Repository


@pytest.fixture
def repository(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    repo = Repository()
    repo.save_cases([])
    repo.save_actions([])
    return repo


@pytest.fixture
def service(repository):
    return ActionService(repository)


def make_case(status=CaseStatus.OPEN):
    return Case(
        report_id=uuid4(),
        severity=CaseSeverity.MINOR,
        priority=Priority.STANDARD,
        status=status,
    )


def test_add_action_saves_action_and_updates_case_status(service, repository):
    case = make_case()
    repository.save_cases([case])

    action = service.add_action(
        case.case_id,
        "Update the medication check process",
        "EMP001",
        date.today(),
        action_type=ActionType.SYSTEM_CHANGE,
    )

    assert repository.load_actions() == [action]
    assert repository.load_cases()[0].status == CaseStatus.ACTIONS_OPEN
    assert action.action_type == ActionType.SYSTEM_CHANGE


@pytest.mark.parametrize(
    ("case", "due_date", "message"),
    [
        (None, date.today(), "Case not found."),
        (CaseStatus.CLOSED, date.today(), "Cannot add actions to a closed case."),
        (CaseStatus.OPEN, date.today() - timedelta(days=1), "Due date cannot be in the past."),
    ],
)
def test_add_action_rejects_invalid_case_or_due_date(
    service, repository, case, due_date, message
):
    if case is None:
        case_id = uuid4()
    else:
        case = make_case(case)
        repository.save_cases([case])
        case_id = case.case_id

    with pytest.raises(ValueError, match=message):
        service.add_action(case_id, "Corrective action", "EMP001", due_date)

    assert repository.load_actions() == []


def test_complete_action_requires_owner_and_evidence(service, repository):
    case = make_case()
    action = Action(case.case_id, "Corrective action", "EMP001", date.today())
    repository.save_cases([case])
    repository.save_actions([action])

    with pytest.raises(PermissionError):
        service.complete_action(action.action_id, "EMP002", "Evidence")
    with pytest.raises(ValueError, match="Evidence note is required"):
        service.complete_action(action.action_id, "EMP001", "  ")

    assert repository.load_actions()[0].status is ActionStatus.OPEN


def test_complete_and_verify_action_updates_status(service, repository):
    case = make_case(CaseStatus.ACTIONS_OPEN)
    action = Action(case.case_id, "Corrective action", "EMP001", date.today())
    repository.save_cases([case])
    repository.save_actions([action])

    completed = service.complete_action(action.action_id, "EMP001", "Work completed")
    assert completed.status == ActionStatus.COMPLETE
    assert repository.load_cases()[0].status == CaseStatus.VERIFYING

    verified = service.verify_action(action.action_id, "EMP002")

    assert verified.status == ActionStatus.VERIFIED
    assert verified.verified_by == "EMP002"
    assert repository.load_actions()[0].status is ActionStatus.VERIFIED


def test_verified_action_cannot_be_verified_again(service, repository):
    case = make_case()
    action = Action(
        case.case_id,
        "Corrective action",
        "EMP001",
        date.today(),
        status=ActionStatus.VERIFIED,
    )
    repository.save_actions([action])

    with pytest.raises(ValueError, match="Only completed actions can be verified"):
        service.verify_action(action.action_id, "EMP002")


def test_get_escalation_level_uses_overdue_thresholds(service):
    due_date = date.today() - timedelta(days=7)
    action = Action(uuid4(), "Corrective action", "EMP001", due_date)

    assert service.get_escalation_level(action) == "unit_manager"
    action.due_date = date.today() - timedelta(days=21)
    assert service.get_escalation_level(action) == "quality_committee"
    action.status = ActionStatus.VERIFIED
    assert service.get_escalation_level(action) is None


def test_view_actions_by_case_displays_action_type(service, repository, capsys):
    case = make_case()
    action = Action(
        case.case_id,
        "Corrective action",
        "EMP001",
        date.today(),
        action_type=ActionType.TRAINING,
    )
    repository.save_actions([action])

    service.view_actions_by_case(case.case_id)

    assert "Type         : training" in capsys.readouterr().out