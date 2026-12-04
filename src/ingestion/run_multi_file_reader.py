
from src.ingestion.multi_file_reader import read_multiple_log_files


def main():
    file_paths = [
        "data/logs/database.log",
        "data/logs/payment.log",
        "data/logs/api.log",
        "data/logs/order.log"
    ]

    combined_logs = read_multiple_log_files(file_paths)

    print("\nMULTI-FILE LOG INGESTION")
    print("=======================")

    print("Total files:", len(file_paths))
    print("Total log entries:", len(combined_logs))

    print("\nCOMBINED LOGS")
    print("-------------")

    for log in combined_logs:
        print(log)


if __name__ == "__main__":
    main()
