from jobs.escalations import EscalationService
from models import  Channel, Case, CaseSeverity, Priority
from uuid import uuid4
from datetime import timezone
from unittest.mock import patch

def test_create_notification():

    service = EscalationService()

    case_id = uuid4()

    notification = service.create_notification(
        case_id=case_id,
        recipient_role="safety_lead",
        channel=Channel.EMAIL
    )

    assert notification.case_id == case_id
    assert notification.recipient_role == "safety_lead"
    assert notification.channel == Channel.EMAIL
    assert notification.status == "pending"

def test_simulate_delivery():

    service = EscalationService()

    notification = service.create_notification(
        case_id=uuid4(),
        recipient_role="safety_lead",
        channel=Channel.EMAIL
    )

    result = service.simulate_delivery(notification)

    assert result.status == "sent"
    assert result.sent_at is not None
    assert result.sent_at.tzinfo == timezone.utc

def create_sample_case() -> Case:
    return Case(
        report_id=uuid4(),
        severity=CaseSeverity.MAJOR,
        priority=Priority.HIGH
    )

def test_escalate_serious_event(capsys):

    service = EscalationService()
    case = create_sample_case()

    with patch(
        "jobs.escalations.time.monotonic",
        side_effect=[10.0, 40.0]
    ):
        notifications = service.escalate_serious_event(case)

    assert len(notifications) == 2

    channels = [n.channel for n in notifications]

    assert Channel.EMAIL in channels
    assert Channel.SMS in channels

    for notification in notifications:
        assert notification.case_id == case.case_id
        assert notification.recipient_role == "safety_lead"
        assert notification.status == "sent"
        assert notification.sent_at is not None

    captured = capsys.readouterr()
    assert "Escalation completed within 60 seconds." in captured.out
    
def test_escalation_at_exactly_60_seconds(capsys):

    service = EscalationService()
    case = create_sample_case()

    with patch(
        "jobs.escalations.time.monotonic",
        side_effect=[10.0, 70.0]
    ):
        service.escalate_serious_event(case)

    captured = capsys.readouterr()

    assert "Escalation completed within 60 seconds." in captured.out

def test_escalation_deadline_exceeded(capsys):

    service = EscalationService()
    case = create_sample_case()

    with patch(
        "jobs.escalations.time.monotonic",
        side_effect=[10.0, 75.0]
    ):
        service.escalate_serious_event(case)

    captured = capsys.readouterr()

    assert "Escalation deadline exceeded." in captured.out