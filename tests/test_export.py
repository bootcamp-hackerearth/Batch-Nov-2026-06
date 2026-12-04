from datetime import date,datetime,timezone
import pytest

from exceptions import InvalidDateRangeError

from reports.export import RegulatoryExporter

def test_in_range_includes_report_date(make_report):
    report = make_report()

    exporter = RegulatoryExporter()

    assert exporter._in_range(
        report,
        date(2026, 12, 1),
        date(2026, 12, 5),
    ) is True

def test_in_range_excludes_report_if_not_in_range(make_report):
    report = make_report()

    exporter = RegulatoryExporter()

    assert exporter._in_range(
        report,
        date(2026, 12, 5),
        date(2026, 12, 10),
    ) is False


def test_build_rows_contains_only_export_columns(make_report):
    report = make_report()
    exporter = RegulatoryExporter()

    rows = exporter.build_rows(
        [report],
        [],
        date_from=date(2000, 1, 1),
        date_to=date(2100, 1, 1),
    )

    assert len(rows) == 1
    assert set(rows[0].keys()) == set(exporter.COLUMNS)


def test_build_rows_excludes_report_outside_date_range(make_report):
    report = make_report()
    exporter = RegulatoryExporter()

    rows = exporter.build_rows(
        [report],
        [],
        date_from=date(2026, 12, 5),
        date_to=date(2026, 12, 10),
    )

    assert rows == []

def test_build_rows_raises_error_for_reversed_date_range():
    exporter = RegulatoryExporter()

    with pytest.raises(InvalidDateRangeError):
        exporter.build_rows(
            [],
            [],
            date_from=date(2026, 12, 10),
            date_to=date(2026, 12, 5),
        )


def test_export_csv_returns_header_when_no_reports():
    exporter = RegulatoryExporter()

    csv_text = exporter.export_csv(
        [],
        [],
        date_from=date(2026, 12, 1),
        date_to=date(2026, 12, 10),
    )

    assert csv_text == "event_date,unit,type,severity,case_status\n"

def test_export_csv_includes_report_row(make_report):
    report = make_report()
    exporter = RegulatoryExporter()

    csv_text = exporter.export_csv(
        [report],
        [],
        date_from=date(2000, 1, 1),
        date_to=date(2100, 1, 1),
    )

    lines = csv_text.splitlines()

    assert len(lines) == 2  
    assert lines[0] == "event_date,unit,type,severity,case_status"

def test_build_rows_sorts_reports_by_event_date(make_report):
    later_report = make_report(
        event_at=datetime(2026, 12, 2, tzinfo=timezone.utc)
    )
    earlier_report = make_report(
        event_at=datetime(2026, 12, 1, tzinfo=timezone.utc)
    )

    exporter = RegulatoryExporter()

    rows = exporter.build_rows(
        [later_report, earlier_report],  
        [],
        date_from=date(2026, 12, 1),
        date_to=date(2026, 12, 2),
    )

    assert [row["event_date"] for row in rows] == [
        "2026-12-01",
        "2026-12-02",
    ]


def test_t07_header_has_no_identifier_columns():
    csv_text = RegulatoryExporter().export_csv(
        [],
        [],
        date_from=date(2026, 12, 1),
        date_to=date(2026, 12, 10),
    )

    header = csv_text.splitlines()[0]

    assert header == "event_date,unit,type,severity,case_status"
    assert "reporter" not in csv_text
    assert "patient" not in csv_text

def test_save_csv_creates_file(tmp_path):
    exporter = RegulatoryExporter()
    file_path = tmp_path / "regulatory_export.csv"

    saved_path = exporter.save_csv(
        file_path,
        [],
        [],
        date_from=date(2026, 12, 1),
        date_to=date(2026, 12, 10),
    )

    assert saved_path == file_path
    assert file_path.exists()
    assert file_path.read_text(encoding="utf-8") == (
        "event_date,unit,type,severity,case_status\n"
    )