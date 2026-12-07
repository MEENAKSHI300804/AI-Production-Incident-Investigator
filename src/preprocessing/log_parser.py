
import re
from datetime import datetime


LOG_PATTERN = re.compile(
    r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) "
    r"(INFO|WARNING|ERROR|CRITICAL) "
    r"(.+)$"
)


def parse_log_entry(log_entry):
    """
    Extract timestamp, severity and message from a log entry.

    Returns:
        A dictionary if the log is valid.
        None if the log format is invalid.
    """

    if not isinstance(log_entry, str):
        return None

    log_entry = log_entry.strip()

    match = LOG_PATTERN.match(log_entry)

    if not match:
        return None

    timestamp, severity, message = match.groups()

    try:
        datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None

    return {
        "timestamp": timestamp,
        "severity": severity,
        "message": message.strip()
    }
