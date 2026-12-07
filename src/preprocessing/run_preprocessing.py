
from src.ingestion.multi_file_reader import read_multiple_log_files
from src.preprocessing.log_preprocessor import preprocess_logs


def main():
    file_paths = [
        "data/logs/database.log",
        "data/logs/payment.log",
        "data/logs/api.log",
        "data/logs/order.log"
    ]

    # Step 1: Read logs from multiple files
    raw_logs = read_multiple_log_files(file_paths)

    # Step 2: Clean and structure the logs
    result = preprocess_logs(raw_logs)

    print("\nLOG PREPROCESSING PIPELINE")
    print("==========================")

    print("Total files:", len(file_paths))
    print("Total raw logs:", result["total_logs"])
    print("Valid logs:", result["valid_logs_count"])
    print("Invalid logs:", result["invalid_logs_count"])

    print("\nSTRUCTURED LOGS")
    print("---------------")

    for log in result["processed_logs"]:
        print(log)

    if result["invalid_logs"]:
        print("\nINVALID LOGS")
        print("------------")

        for log in result["invalid_logs"]:
            print(log)


if __name__ == "__main__":
    main()
