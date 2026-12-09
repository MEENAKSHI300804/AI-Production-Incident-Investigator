
from datetime import datetime
import re


TIMESTAMP_PATTERN = re.compile(
    r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})"
)


def get_error_message(log):
    """Extract the message from an ERROR or CRITICAL log entry."""

    match = re.search(
        r"\b(?:ERROR|CRITICAL)\s+(.+)$",
        log,
        flags=re.IGNORECASE
    )

    if not match:
        return log.strip()

    return match.group(1).strip()


def get_timestamp(error):
    """Extract the timestamp from a log entry."""

    match = TIMESTAMP_PATTERN.match(error)

    if not match:
        raise ValueError(
            f"Invalid timestamp in error log: {error}"
        )

    return datetime.strptime(
        match.group(1),
        "%Y-%m-%d %H:%M:%S"
    )


def detect_repeated_errors(error_logs):
    error_frequency = {}

    for log in error_logs:
        message = get_error_message(log)

        error_frequency[message] = (
            error_frequency.get(message, 0) + 1
        )

    repeated_errors = {}

    for message, count in error_frequency.items():
        if count > 1:
            repeated_errors[message] = count

    return repeated_errors


def detect_errors_close_in_time(error_logs, time_window=10):
    detected_groups = []

    for i in range(len(error_logs)):
        current_time = get_timestamp(error_logs[i])

        nearby_errors = []

        for j in range(i + 1, len(error_logs)):
            next_time = get_timestamp(error_logs[j])

            difference = (
                next_time - current_time
            ).total_seconds()

            if 0 <= difference <= time_window:
                nearby_errors.append(error_logs[j])

            elif difference > time_window:
                break

        if nearby_errors:
            detected_groups.append({
                "starting_error": error_logs[i],
                "related_errors": nearby_errors
            })

    return detected_groups
