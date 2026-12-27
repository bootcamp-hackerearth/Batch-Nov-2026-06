from datetime import date, datetime, timedelta


class ExportRequestValidationError(Exception):

    def __init__(self, error, message):
        self.error = error
        self.message = message
        super().__init__(message)


def validate_export_dates(from_date, to_date):

    # 1. Check whether both dates are provided
    if not from_date or not to_date:
        raise ExportRequestValidationError(
            "missing_date_range",
            "Both from and to dates are required."
        )

    # 2. Convert strings into date objects
    try:
        start_date = date.fromisoformat(from_date)
        end_date = date.fromisoformat(to_date)

    except ValueError:
        raise ExportRequestValidationError(
            "invalid_date_format",
            "Dates must be in YYYY-MM-DD format."
        )

    # 3. Validate date range
    if start_date > end_date:
        raise ExportRequestValidationError(
            "invalid_date_range",
            "The from date cannot be later than the to date."
        )

    # 4. Convert dates into datetime boundaries
    start_datetime = datetime.combine(
        start_date,
        datetime.min.time()
    )

    # Exclusive upper boundary includes the entire end date
    end_datetime = datetime.combine(
        end_date + timedelta(days=1),
        datetime.min.time()
    )

    return start_datetime, end_datetime