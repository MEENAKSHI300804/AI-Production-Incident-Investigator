
import re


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


def normalize_log_message(log):
    """
    Remove timestamps and severity levels so that
    repeated versions of the same message are recognised.
    """

    message = re.sub(
        r"^\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\s+",
        "",
        log
    )

    message = re.sub(
        r"^(INFO|WARNING|ERROR|CRITICAL)\s+",
        "",
        message,
        flags=re.IGNORECASE
    )

    return message.strip().lower()


def diagnose_root_cause(error_logs):

    scores = {}
    unique_evidence_scores = {}
    evidence = {}
    unique_messages = {}

    # Step 1: Initialise all categories
    for failure in ROOT_CAUSE_RULES:

        scores[failure] = 0

        unique_evidence_scores[failure] = 0

        evidence[failure] = []

        unique_messages[failure] = set()

    # Step 2: Match log messages against keywords
    for log in error_logs:

        log_lower = log.lower()

        normalized_message = normalize_log_message(log)

        for failure, keywords in ROOT_CAUSE_RULES.items():

            for keyword in keywords:

                if keyword in log_lower:

                    # Count every matching occurrence
                    scores[failure] += 1

                    # Preserve all supporting log entries
                    evidence[failure].append(log)

                    # Count only distinct messages
                    unique_messages[failure].add(
                        normalized_message
                    )

                    break

    # Step 3: Calculate unique evidence scores
    for failure in ROOT_CAUSE_RULES:

        unique_evidence_scores[failure] = len(
            unique_messages[failure]
        )

    # Step 4: Calculate confidence using unique evidence
    highest_score = max(
        unique_evidence_scores.values(),
        default=0
    )

    total_score = sum(
        unique_evidence_scores.values()
    )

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
            for failure, score in unique_evidence_scores.items()
            if score == highest_score
        ]

        if len(top_failures) > 1:

            predicted_failure = "Ambiguous"

            diagnosis_note = (
                "Multiple failure types have equal unique "
                "evidence scores. More evidence is required."
            )

        elif highest_score < MINIMUM_EVIDENCE:

            predicted_failure = "Unknown"

            diagnosis_note = (
                "The available unique evidence is too weak "
                "to make a reliable prediction."
            )

        else:

            predicted_failure = top_failures[0]

            diagnosis_note = (
                "A likely failure type was identified "
                "using unique rule-based evidence. "
                "Repeated occurrences are preserved separately. "
                "This is not a confirmed root cause."
            )

    # Step 7: Return investigation results
    return {
        "predicted_failure": predicted_failure,
        "scores": scores,
        "unique_evidence_scores": unique_evidence_scores,
        "evidence": evidence,
        "confidence_percentage": confidence_percentage,
        "confidence_level": confidence_level,
        "diagnosis_note": diagnosis_note
    }
