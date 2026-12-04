import pytest
from datetime import datetime, timezone

from models.enums import CaseStatus, ActionStatus
from exceptions import CaseClosedError, CaseNotClosableError
from cases.closing_rules import ClosingRules


def test_cannot_close_when_action_is_not_verified(make_case, make_action):
    case = make_case(status=CaseStatus.VERIFYING)
    action = make_action(case_id=case.case_id, status=ActionStatus.OPEN)

    rules = ClosingRules()

    with pytest.raises(CaseNotClosableError):
        rules.check_can_close(
            case,
            [action],
            closing_note="Investigation completed",
        )

def test_cannot_close_with_blank_closing_note(make_case, make_action):
    case = make_case(status=CaseStatus.VERIFYING)
    action = make_action(
        case_id=case.case_id,
        status=ActionStatus.VERIFIED,
    )

    rules = ClosingRules()

    with pytest.raises(CaseNotClosableError):
        rules.check_can_close(
            case,
            [action],
            closing_note="   ",
        )

def test_cannot_close_without_actions(make_case):
    case = make_case(status=CaseStatus.VERIFYING)

    rules = ClosingRules()

    with pytest.raises(CaseNotClosableError):
        rules.check_can_close(
            case,
            [],
            closing_note="Investigation completed",
        )

def test_cannot_close_already_closed_case(make_case):
    case = make_case(status=CaseStatus.CLOSED)

    rules = ClosingRules()

    with pytest.raises(CaseClosedError):
        rules.check_can_close(
            case,
            [],
            closing_note="Investigation completed",
        )

def test_can_close_when_all_conditions_are_met(make_case, make_action):
    case = make_case(status=CaseStatus.VERIFYING)
    action = make_action(
        case_id=case.case_id,
        status=ActionStatus.VERIFIED,
    )

    rules = ClosingRules()

    result = rules.check_can_close(
        case,
        [action],
        closing_note="Investigation completed",
    )

    assert result is None


def test_close_case_successfully(make_case, make_action):
    case = make_case(status=CaseStatus.VERIFYING)
    action = make_action(
        case_id=case.case_id,
        status=ActionStatus.VERIFIED,
    )

    now = datetime(2026, 12, 4, 10, 0, tzinfo=timezone.utc)

    rules = ClosingRules()

    result = rules.close_case(
        case,
        [action],
        closing_note="Investigation completed",
        now=now,
    )

    assert result is case
    assert case.status == CaseStatus.CLOSED
    assert case.closing_note == "Investigation completed"
    assert case.closed_at == now