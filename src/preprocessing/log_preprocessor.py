
from src.preprocessing.log_cleaner import clean_logs
from src.preprocessing.log_parser import parse_log_entry


def preprocess_logs(raw_logs):
    """
    Clean raw logs and convert valid entries into structured records.

    Returns:
        A dictionary containing:
        - processed_logs
        - invalid_logs
        - total_logs
        - valid_logs_count
        - invalid_logs_count
    """

    cleaned_logs = clean_logs(raw_logs)

    processed_logs = []
    invalid_logs = []

    for log in cleaned_logs:
        parsed_log = parse_log_entry(log)

        if parsed_log is not None:
            processed_logs.append(parsed_log)
        else:
            invalid_logs.append(log)

    return {
        "processed_logs": processed_logs,
        "invalid_logs": invalid_logs,
        "total_logs": len(raw_logs),
        "valid_logs_count": len(processed_logs),
        "invalid_logs_count": len(invalid_logs)
    }
