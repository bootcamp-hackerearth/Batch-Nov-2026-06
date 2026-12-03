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

