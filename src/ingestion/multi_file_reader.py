
from pathlib import Path


def read_multiple_log_files(file_paths):
    """
    Read multiple log files and combine their contents.

    Raises:
        FileNotFoundError: If a log file does not exist.
        OSError: If a log file cannot be read.
    """

    combined_logs = []

    for file_path in file_paths:
        path = Path(file_path)

        try:
            with path.open("r", encoding="utf-8") as file:
                logs = file.readlines()

        except FileNotFoundError as error:
            raise FileNotFoundError(
                f"Log file not found: {path}"
            ) from error

        except OSError as error:
            raise OSError(
                f"Unable to read log file: {path}. Reason: {error}"
            ) from error

        for log in logs:
            log = log.strip()

            if log:
                combined_logs.append(log)

    return combined_logs
