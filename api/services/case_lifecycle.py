
from api.extensions import db
from api.orm_models import CaseModel, ActionModel


def update_case_status(case_id):
    """
    Mirrors ActionService._update_case_status(),
    but operates on MySQL through SQLAlchemy.
    """

    case = db.session.get(CaseModel, case_id)

    if case is None or case.status == "closed":
        return

    actions = db.session.execute(
        db.select(ActionModel).where(
            ActionModel.case_id == case_id
        )
    ).scalars().all()

    if not actions:
        return

    if all(
        action.status in ("complete", "verified")
        for action in actions
    ):
        case.status = "verifying"
    else:
        case.status = "actions_open"
