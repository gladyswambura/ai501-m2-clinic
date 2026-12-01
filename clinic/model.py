"""Logistic regression: the chance that a patient misses an appointment."""
import json
import math

SCALE = {"days_ahead": 60, "previous_missed": 3, "distance_km": 40, "reminder_sent": 1}


def sigmoid(z):
    if z >= 0:
        return 1 / (1 + math.exp(-z))
    return math.exp(z) / (1 + math.exp(z))


def inputs(row):
    return [1.0] + [row[name] / size for name, size in SCALE.items()]


def predict(weights, row):
    return sigmoid(sum(w * x for w, x in zip(weights, inputs(row))))


def train(rows, steps=800, rate=1.0):
    """Gradient descent: change the weights a little to reduce the error."""
    data = [(inputs(row), row["missed"]) for row in rows]
    weights = [0.0] * len(data[0][0])
    for _ in range(steps):
        slope = [0.0] * len(weights)
        for x, missed in data:
            error = sigmoid(sum(w * v for w, v in zip(weights, x))) - missed
            for j, v in enumerate(x):
                slope[j] += error * v
        weights = [w - rate * s / len(data) for w, s in zip(weights, slope)]
    return weights


def save(weights, path="model.json"):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(weights, f)


def load(path="model.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)