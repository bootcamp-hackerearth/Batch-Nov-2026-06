class SafetyReportingError(Exception):
    """Base exception for our application."""


class DuplicateCaseError(SafetyReportingError):
    """More than one case exists for the same report."""


class InvalidDateRangeError(SafetyReportingError):
    """date_from is after date_to (used by the export)."""

class CaseClosedError(SafetyReportingError):
    """Raised when trying to close a case that is already closed."""


class CaseNotClosableError(SafetyReportingError):
    """Raised when a case does not meet the requirements for closing."""

class OwnerPermissionError(SafetyReportingError):
    """Raised when initiator is not same as the owner"""


class InvalidFilterError(SafetyReportingError):
    """Raised when an invalid case filter is provided."""
    pass


class CaseNotFoundError(SafetyReportingError):
    """Raised when the requested case does not exist."""
    pass


class InvalidInvestigationError(SafetyReportingError):
    """Raised when investigation data is invalid."""
    pass


class InvalidActionError(SafetyReportingError):
    pass

class PastDueDateError(SafetyReportingError):
    pass

class ActionNotFoundError(SafetyReportingError):
    """Raised when the requested action does not exist."""


class ActionStateError(SafetyReportingError):
    """Raised when an action cannot be completed in its current state."""
    

class ActionNotCompleteError(SafetyReportingError):
    """Raised when someone tries to verify an action that is not complete."""