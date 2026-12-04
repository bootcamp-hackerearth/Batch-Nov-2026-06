import time
from datetime import datetime, timezone

from models import Notification, Channel, Case
from config import SERIOUS_ESCALATION_SECONDS

class EscalationService:
    

    def create_notification(self, case_id, recipient_role, channel):
        notification = Notification(
            case_id=case_id,
            recipient_role=recipient_role,
            channel=channel,
            status="pending"
        )

        return notification

    def simulate_delivery(self, notification):
        print(
            f"Sending {notification.channel.value} "
            f"notification to {notification.recipient_role}"
        )

        notification.status = "sent"
        notification.sent_at = datetime.now(timezone.utc)

        return notification

    def escalate_serious_event(self, case):

        start_time = time.monotonic()

        notifications = []

        for channel in (Channel.EMAIL, Channel.SMS):

            notification = self.create_notification(
                case_id=case.case_id,
                recipient_role="safety_lead",
                channel=channel
            )

            self.simulate_delivery(notification)
            notifications.append(notification)

        elapsed_time = time.monotonic() - start_time

        if elapsed_time <= SERIOUS_ESCALATION_SECONDS:
            print("Escalation completed within 60 seconds.")
        else:
            print("Escalation deadline exceeded.")

        return notifications