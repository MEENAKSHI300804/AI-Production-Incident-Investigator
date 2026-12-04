
import pytest

from src.ingestion.multi_file_reader import read_multiple_log_files


def test_read_multiple_log_files(tmp_path):
    database_file = tmp_path / "database.log"
    payment_file = tmp_path / "payment.log"

    database_file.write_text(
        "ERROR Database timeout\nINFO Database started\n",
        encoding="utf-8"
    )
    payment_file.write_text(
        "ERROR Payment failed\n",
        encoding="utf-8"
    )

    result = read_multiple_log_files([
        database_file,
        payment_file
    ])

    assert len(result) == 3
    assert "ERROR Database timeout" in result
    assert "INFO Database started" in result
    assert "ERROR Payment failed" in result


def test_missing_file_raises_error(tmp_path):
    missing_file = tmp_path / "missing.log"

    with pytest.raises(FileNotFoundError, match="Log file not found"):
        read_multiple_log_files([missing_file])


def test_empty_file_returns_empty_list(tmp_path):
    empty_file = tmp_path / "empty.log"
    empty_file.write_text("", encoding="utf-8")

    result = read_multiple_log_files([empty_file])

    assert result == []


def test_empty_lines_are_ignored(tmp_path):
    log_file = tmp_path / "sample.log"
    log_file.write_text(
        "ERROR Database timeout\n\n   \nINFO Service started\n",
        encoding="utf-8"
    )

    result = read_multiple_log_files([log_file])

    assert len(result) == 2
    assert result == [
        "ERROR Database timeout",
        "INFO Service started"
    ]


def test_unreadable_file_raises_error(tmp_path, monkeypatch):
    log_file = tmp_path / "unreadable.log"
    log_file.write_text("ERROR Something failed", encoding="utf-8")

    original_open = type(log_file).open

    def mock_open(path, *args, **kwargs):
        if path == log_file:
            raise PermissionError("Access denied")

        return original_open(path, *args, **kwargs)

    monkeypatch.setattr(type(log_file), "open", mock_open)

    with pytest.raises(OSError, match="Unable to read log file"):
        read_multiple_log_files([log_file])
