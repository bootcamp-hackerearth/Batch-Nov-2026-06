import os
from datetime import datetime
import pytest
import config
from intake.exceptions import ValidationError
from intake.submission import ReportSubmission
from intake.validation import ReportValidator
from models.enums import EventType, SeverityEstimate
from models.event_report import EventReport

# test-only name list (the real list comes from the safety team)
validator = ReportValidator(["Ravi"])


def test_1001_characters_rejected():
    with pytest.raises(ValidationError):
        validator.check_narrative("a" * 1001)


def test_error_code_is_422():
    with pytest.raises(ValidationError) as error:
        validator.check_narrative("a" * 1001)
    assert error.value.status_code == 422


def test_1000_characters_accepted():
    text = "a" * 1000
    assert validator.check_narrative(text) == text


def test_patient_name_rejected():
    with pytest.raises(ValidationError):
        validator.check_narrative("Ravi fell near the bed")


def test_normal_description_accepted():
    text = "Patient fell near the bed"
    assert validator.check_narrative(text) == text


def test_anonymous_report_has_no_reporter_ref():
    # use temporary file names, so the real data folder is not changed
    config.REPORTS_FILE = "test_reports.json"
    config.IDENTITIES_FILE = "test_identities.json"

    report = EventReport(datetime(2026, 12, 2, 14, 30), "4",
    EventType.FALL, SeverityEstimate.MINOR, "Patient slipped.")
    ReportSubmission(validator).submit(report)   # no reporter ID means anonymous

    assert os.path.exists("test_reports.json")           # the report was saved
    assert not os.path.exists("test_identities.json")    # no reporter ID was saved

    os.remove("test_reports.json")   # clean up the temporary file