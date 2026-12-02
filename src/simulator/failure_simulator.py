
import json
import random
from datetime import datetime, timedelta
from pathlib import Path


FAILURE_SCENARIOS = {
    "database": {
        "ground_truth": "Database Connection Failure",
        "logs": [
            "INFO Application health check passed",
            "WARNING Database response time increased",
            "ERROR Database connection timeout",
            "INFO User authentication successful",
            "ERROR Database connection refused",
            "ERROR Payment processing failed",
            "WARNING Cache response time increased",
            "ERROR Order creation failed",
            "ERROR Database connection timeout",
            "ERROR Cache refresh failed"
        ]
    },

    "payment": {
        "ground_truth": "Payment Gateway Failure",
        "logs": [
            "INFO Payment request received",
            "WARNING Payment gateway response delayed",
            "INFO User authentication successful",
            "ERROR Payment gateway timeout",
            "ERROR Payment transaction failed",
            "WARNING Payment retry scheduled",
            "ERROR Payment service unavailable",
            "ERROR Email notification failed"
        ]
    },

    "api": {
        "ground_truth": "API Service Failure",
        "logs": [
            "INFO API request received",
            "WARNING API response time increased",
            "INFO Authentication token validated",
            "ERROR API request timeout",
            "ERROR Service unavailable",
            "WARNING API retry scheduled",
            "ERROR API internal server error",
            "ERROR Cache refresh failed"
        ]
    },

    "order": {
        "ground_truth": "Order Processing Failure",
        "logs": [
            "INFO Order request received",
            "WARNING Order processing delayed",
            "INFO Inventory check completed",
            "ERROR Order validation failed",
            "ERROR Order creation failed",
            "WARNING Shipping estimate delayed",
            "ERROR Order processing service unavailable",
            "ERROR Email notification failed"
        ]
    }
}


def simulate_failure(scenario):

    if scenario not in FAILURE_SCENARIOS:
        raise ValueError(
            f"Unknown scenario: {scenario}. "
            f"Choose from: {list(FAILURE_SCENARIOS.keys())}"
        )

    selected_scenario = FAILURE_SCENARIOS[scenario]

    ground_truth = selected_scenario["ground_truth"]

    logs = selected_scenario["logs"]

    start_time = datetime.now()

    generated_logs = []

    for index, message in enumerate(logs):

        timestamp = start_time + timedelta(seconds=index * 5)

        log_entry = (
            f"{timestamp.strftime('%Y-%m-%d %H:%M:%S')} "
            f"{message}"
        )

        generated_logs.append(log_entry)

    return {
        "scenario": scenario,
        "ground_truth": ground_truth,
        "generated_at": start_time.strftime("%Y-%m-%d %H:%M:%S"),
        "logs": generated_logs
    }


def save_simulation(simulation):

    output_directory = Path("data/simulations")

    output_directory.mkdir(parents=True, exist_ok=True)

    log_file = output_directory / "simulated_incident.log"

    truth_file = output_directory / "ground_truth.json"

    with open(log_file, "w") as file:
        file.write("\n".join(simulation["logs"]))

    ground_truth = {
        "scenario": simulation["scenario"],
        "actual_failure": simulation["ground_truth"],
        "generated_at": simulation["generated_at"]
    }

    with open(truth_file, "w") as file:
        json.dump(ground_truth, file, indent=4)

    print("\nSimulation completed!")

    print("Generated logs:", log_file)

    print("Ground truth:", truth_file)


if __name__ == "__main__":

    scenario = random.choice(
        list(FAILURE_SCENARIOS.keys())
    )

    simulation = simulate_failure(scenario)

    print("\nPRODUCTION FAILURE SIMULATOR")
    print("============================")

    print("Selected scenario:", scenario)

    print("Actual failure:", simulation["ground_truth"])

    print("\nGENERATED LOGS")

    for log in simulation["logs"]:
        print(log)

    save_simulation(simulation)
