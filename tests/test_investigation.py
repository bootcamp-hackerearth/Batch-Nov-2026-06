import pytest
from uuid import uuid4

from models.enums import CaseStatus


def test_update_case(investigation_manager, case):
    result = investigation_manager.update_case(
        str(case.case_id),
        "people",
        "Insufficient staff training"
    )

    assert result is True

    updated_case = investigation_manager.case_manager.get_case(str(case.case_id))

    assert updated_case.root_cause["people"] == "Insufficient staff training"
    assert updated_case.status == CaseStatus.INVESTIGATING


def test_update_case_not_found(investigation_manager):
    with pytest.raises(ValueError, match="Investigation case not found"):
        investigation_manager.update_case(
            "00000000-0000-0000-0000-000000000000",
            "people",
            "Test detail"
        )


def test_update_case_invalid_category(investigation_manager, case):
    with pytest.raises(ValueError, match="Invalid root cause category"):
        investigation_manager.update_case(
            str(case.case_id),
            "location",
            "Test detail"
        )