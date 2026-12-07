
def clean_logs(log_entries):
    """
    Clean raw log entries.

    Removes:
    - None values
    - Empty log entries
    - Leading and trailing whitespace

    Args:
        log_entries: List of raw log entries.

    Returns:
        A list containing cleaned log entries.
    """

    cleaned_logs = []

    for log in log_entries:

        if log is None:
            continue

        cleaned_log = log.strip()

        if cleaned_log:
            cleaned_logs.append(cleaned_log)

    return cleaned_logs
