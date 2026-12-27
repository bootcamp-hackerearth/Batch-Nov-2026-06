from sqlalchemy import select

from api.extensions import db
from api.orm_models import PatternAlert


class PatternRepository:

    def get_patterns(self, status=None):

        query = select(PatternAlert)

        if status is not None:
            query = query.where(
                PatternAlert.status == status
            )
            
        query = query.order_by(
            PatternAlert.window_end.desc()
        )

        alerts = db.session.execute(query).scalars().all()

        return alerts
