from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4

from models.enums import Channel


@dataclass
class Notification:
    case_id: str
    recipient_role: str
    channel: Channel
    status: str

    id: str = field(default_factory=lambda: str(uuid4()))

    sent_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )