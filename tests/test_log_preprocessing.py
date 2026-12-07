
from src.preprocessing.log_cleaner import clean_logs
from src.preprocessing.log_parser import parse_log_entry


def test_clean_logs_removes_whitespace_and_empty_entries():
    logs = [
        "  ERROR Database timeout  ",
        "",
        None,
        " INFO Server started "
    ]

    result = clean_logs(logs)

    assert result == [
        "ERROR Database timeout",
        "INFO Server started"
    ]


def test_parse_valid_error_log():
    log = "2026-12-04 10:00:05 ERROR Database connection timeout"

    result = parse_log_entry(log)

    assert result == {
        "timestamp": "2026-12-04 10:00:05",
        "severity": "ERROR",
        "message": "Database connection timeout"
    }


def test_parse_warning_log():
    log = "2026-12-04 10:01:05 WARNING Payment retry initiated"

    result = parse_log_entry(log)

    assert result["severity"] == "WARNING"
    assert result["message"] == "Payment retry initiated"


def test_parse_invalid_log_format():
    log = "Database connection timeout"

    result = parse_log_entry(log)

    assert result is None


def test_parse_invalid_timestamp():
    log = "2026-15-40 10:00:05 ERROR Database timeout"

    result = parse_log_entry(log)

    assert result is None


def test_parse_empty_log():
    result = parse_log_entry("")

    assert result is None


def test_parse_non_string_input():
    result = parse_log_entry(None)

    assert result is None
