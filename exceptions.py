class SafetyReportingError(Exception):
    """Base exception for our application."""


class DuplicateCaseError(SafetyReportingError):
    """More than one case exists for the same report."""


class InvalidDateRangeError(SafetyReportingError):
    """date_from is after date_to (used by the export)."""