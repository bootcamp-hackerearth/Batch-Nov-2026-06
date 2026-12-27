from api.repositories.pattern_repository import PatternRepository


class PatternService:

    def __init__(self):
        self.pattern_repository = PatternRepository()

    def get_patterns(self, status=None):

        alerts = self.pattern_repository.get_patterns(status)

        return [
            {
                "alert_id": str(alert.alert_id),
                "unit_id": alert.unit_id,
                "event_type": alert.event_type.value,
                "count": len(alert.report_ids)
            }
            for alert in alerts
        ]