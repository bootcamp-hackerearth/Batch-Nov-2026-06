from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4, UUID

from models.enums import Channel


@dataclass
class Notification:
    case_id: UUID
    recipient_role: str
    channel: Channel
    status: str

    id: UUID = field(default_factory=uuid4)

    sent_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )