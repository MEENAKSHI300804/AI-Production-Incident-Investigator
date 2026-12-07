
from src.preprocessing.log_preprocessor import preprocess_logs


def test_preprocess_valid_logs():
    logs = [
        "2026-12-04 10:00:05 ERROR Database timeout",
        "2026-12-04 10:01:05 WARNING Payment retry"
    ]

    result = preprocess_logs(logs)

    assert result["total_logs"] == 2
    assert result["valid_logs_count"] == 2
    assert result["invalid_logs_count"] == 0
    assert len(result["processed_logs"]) == 2


def test_preprocess_invalid_logs():
    logs = [
        "Invalid log entry",
        "Another invalid entry"
    ]

    result = preprocess_logs(logs)

    assert result["valid_logs_count"] == 0
    assert result["invalid_logs_count"] == 2


def test_preprocess_mixed_logs():
    logs = [
        "2026-12-04 10:00:05 ERROR Database timeout",
        "",
        "Invalid log entry",
        "2026-12-04 10:01:05 WARNING Payment retry"
    ]

    result = preprocess_logs(logs)

    assert result["total_logs"] == 4
    assert result["valid_logs_count"] == 2
    assert result["invalid_logs_count"] == 1


def test_preprocess_empty_input():
    result = preprocess_logs([])

    assert result["total_logs"] == 0
    assert result["valid_logs_count"] == 0
    assert result["invalid_logs_count"] == 0
    assert result["processed_logs"] == []
    assert result["invalid_logs"] == []
