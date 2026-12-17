from models.enums import ActionStatus, CaseStatus


def refresh_case_status(case, actions):

    all_finished = all(
        action.status in (
            ActionStatus.COMPLETE,
            ActionStatus.VERIFIED
        )
        for action in actions
    )

    if all_finished:
        case.status = CaseStatus.VERIFYING
    else:
        case.status = CaseStatus.ACTIONS_OPEN