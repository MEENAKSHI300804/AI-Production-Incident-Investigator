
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


MINIMUM_EVIDENCE = 2


def diagnose_root_cause(error_logs):

    scores = {}
    evidence = {}

    # Step 1: Initialise scores
    for failure in ROOT_CAUSE_RULES:
        scores[failure] = 0
        evidence[failure] = []

    # Step 2: Match log messages against keywords
    for log in error_logs:

        log_lower = log.lower()

        for failure, keywords in ROOT_CAUSE_RULES.items():

            for keyword in keywords:

                if keyword in log_lower:
                    scores[failure] += 1
                    evidence[failure].append(log)
                    break

    # Step 3: Find the highest score
    highest_score = max(scores.values(), default=0)
    total_score = sum(scores.values())

    # Step 4: Calculate heuristic confidence
    if total_score == 0:
        confidence_percentage = 0

    else:
        evidence_strength = min(
            highest_score / MINIMUM_EVIDENCE,
            1
        )

        prediction_strength = highest_score / total_score

        confidence_percentage = round(
            evidence_strength * prediction_strength * 100
        )

    # Step 5: Determine confidence level
    if confidence_percentage >= 80:
        confidence_level = "High"

    elif confidence_percentage >= 60:
        confidence_level = "Medium"

    else:
        confidence_level = "Low"

    # Step 6: Determine predicted failure
    if highest_score == 0:

        predicted_failure = "Unknown"

        diagnosis_note = (
            "No matching evidence was found. "
            "Further investigation is required."
        )

    else:

        top_failures = [
            failure
            for failure, score in scores.items()
            if score == highest_score
        ]

        if len(top_failures) > 1:

            predicted_failure = "Ambiguous"

            diagnosis_note = (
                "Multiple failure types have equal scores. "
                "More evidence is required."
            )

        elif highest_score < MINIMUM_EVIDENCE:

            predicted_failure = "Unknown"

            diagnosis_note = (
                "The available evidence is too weak "
                "to make a reliable prediction."
            )

        else:

            predicted_failure = top_failures[0]

            diagnosis_note = (
                "A likely failure type was identified "
                "using rule-based evidence. "
                "It is not a confirmed root cause."
            )

    # Step 7: Return results
    return {
        "predicted_failure": predicted_failure,
        "scores": scores,
        "evidence": evidence,
        "confidence_percentage": confidence_percentage,
        "confidence_level": confidence_level,
        "diagnosis_note": diagnosis_note
    }
