from datetime import timezone


def to_db(dt):
    if dt is None:
        return None

    if dt.tzinfo is None:
        raise ValueError("Datetime must be timezone-aware")

    return dt.astimezone(timezone.utc).replace(tzinfo=None)


def from_db(dt):
    if dt is None:
        return None

    return dt.replace(tzinfo=timezone.utc)