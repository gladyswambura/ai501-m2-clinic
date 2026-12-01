"""Compare predictions with what happened, overall and for each area."""


def brier(predictions, outcomes):
    """Average squared error of probabilities. Smaller is better."""
    return sum((p - y) ** 2 for p, y in zip(predictions, outcomes)) / len(outcomes)


def summary(rows, predictions):
    report = {}
    for group in ("all", "town", "rural"):
        chosen = [(p, r["missed"]) for p, r in zip(predictions, rows)
                  if group == "all" or r["area"] == group]
        if not chosen:
            continue
        predicted = [p for p, _ in chosen]
        actual = [y for _, y in chosen]
        report[group] = {
            "count": len(chosen),
            "actual_rate": sum(actual) / len(actual),
            "predicted_rate": sum(predicted) / len(predicted),
            "brier": brier(predicted, actual),
        }
    return report