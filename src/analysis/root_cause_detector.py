
ROOT_CAUSE_RULES = {
    "Database Connection Failure": [
        "database connection timeout",
        "database connection refused"
    ],

    "Payment Gateway Failure": [
        "payment gateway",
        "payment transaction",
        "payment service"
    ],

    "API Service Failure": [
        "api request",
        "api internal server"
    ],

    "Order Processing Failure": [
        "order validation",
        "order creation",
        "order processing"
    ]
}


def diagnose_root_cause(error_logs):

    scores = {}
    evidence = {}

    # Initialise scores
    for failure in ROOT_CAUSE_RULES:
        scores[failure] = 0
        evidence[failure] = []

    # Match log messages against keywords
    for log in error_logs:

        log_lower = log.lower()

        for failure, keywords in ROOT_CAUSE_RULES.items():

            for keyword in keywords:

                if keyword in log_lower:

                    scores[failure] += 1
                    evidence[failure].append(log)

                    break

    # Find the highest score
    highest_score = max(scores.values(), default=0)

    if highest_score == 0:
        predicted_failure = "Unknown"

    else:
        top_failures = [
            failure
            for failure, score in scores.items()
            if score == highest_score
        ]

        if len(top_failures) > 1:
            predicted_failure = "Ambiguous"
        else:
            predicted_failure = top_failures[0]

    return {
        "predicted_failure": predicted_failure,
        "scores": scores,
        "evidence": evidence,
        "diagnosis_note": (
            "This is a rule-based prediction. "
            "It is not a confirmed root cause."
        )
    }
