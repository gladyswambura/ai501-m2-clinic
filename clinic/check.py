"""Check a request before the service accepts it."""

LIMITS = {"days_ahead": (0, 365), "previous_missed": (0, 100),
          "distance_km": (0, 1000), "reminder_sent": (0, 1)}


def check(request):
    if not isinstance(request, dict):
        raise ValueError("request must be a dictionary")
    clean = {}
    for name, (low, high) in LIMITS.items():
        value = request.get(name)
        # type() is used so that True and False are not treated as numbers
        if type(value) not in (int, float) or not low <= value <= high:
            raise ValueError(f"{name} must be a number from {low} to {high}")
        clean[name] = value
    return clean