"""Made-up clinic appointments. No real patient data is used."""
import math
import random


def make_appointments(count, seed):
    rng = random.Random(seed)
    rows = []
    for _ in range(count):
        area = "rural" if rng.random() < 0.3 else "town"
        row = {
            "area": area,
            "days_ahead": rng.randint(0, 60),
            "previous_missed": rng.choice([0, 0, 0, 1, 1, 2, 3]),
            "distance_km": rng.randint(8, 40) if area == "rural" else rng.randint(1, 12),
            "reminder_sent": rng.randint(0, 1),
        }
        # The invented "truth" that decides who misses the appointment
        z = (-2.0 + 0.02 * row["days_ahead"] + 0.6 * row["previous_missed"]
             + 0.05 * row["distance_km"] - 0.8 * row["reminder_sent"])
        row["missed"] = 1 if rng.random() < 1 / (1 + math.exp(-z)) else 0
        rows.append(row)
    return rows