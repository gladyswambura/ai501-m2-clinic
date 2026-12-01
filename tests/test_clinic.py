import json
import random

import pytest

from clinic.check import check
from clinic.data import make_appointments
from clinic.evaluate import brier, summary
from clinic.model import load, predict, save, sigmoid, train
from clinic.service import ClinicService

GOOD = {"days_ahead": 10, "previous_missed": 1, "distance_km": 5, "reminder_sent": 1}
WEIGHTS = [-1.0, 1.0, 1.0, 1.0, -1.0]


def make(tmp_path, **options):
    return ClinicService(WEIGHTS, db_path=tmp_path / "j.db",
                         log_path=tmp_path / "e.log", **options)


def test_data_is_repeatable():
    assert make_appointments(50, seed=7) == make_appointments(50, seed=7)


def test_model_learns_better_than_a_flat_guess(tmp_path):
    rows = make_appointments(1000, seed=1)
    weights = train(rows, steps=300)
    outcomes = [r["missed"] for r in rows]
    average = sum(outcomes) / len(outcomes)
    assert brier([predict(weights, r) for r in rows], outcomes) < brier([average] * 1000, outcomes)
    save(weights, tmp_path / "m.json")
    assert load(tmp_path / "m.json") == weights


def test_sigmoid_limits():
    assert sigmoid(0) == 0.5
    assert sigmoid(1000) == 1.0
    assert sigmoid(-1000) == 0.0


def test_summary_shows_each_group():
    rows = [{"area": "town", "missed": 1}, {"area": "town", "missed": 0}]
    report = summary(rows, [0.5, 0.5])
    assert report["town"]["actual_rate"] == 0.5
    assert "rural" not in report


@pytest.mark.parametrize("value", [-1, 10 ** 400, float("nan"), float("inf"), "3", True, None])
def test_bad_values_are_rejected(value):
    with pytest.raises(ValueError):
        check({**GOOD, "distance_km": value})


def test_fuzz_random_input_never_crashes():
    rng = random.Random(3)
    junk = [None, True, -5, 0, 7, 2.5, 1e308, float("nan"), "x", [], {}]
    for _ in range(3000):
        request = {name: rng.choice(junk) for name in GOOD if rng.random() < 0.9}
        try:
            check(request)
        except ValueError:
            pass  # rejecting is correct; any other error fails the test


def test_not_a_dictionary():
    with pytest.raises(ValueError):
        check([1, 2])


def test_accept_reject_duplicate(tmp_path):
    service = make(tmp_path)
    assert service.submit("a", GOOD) == "accepted"
    assert service.submit("a", GOOD) == "duplicate"
    assert service.submit("b", {}) == "rejected"
    service.close()
    lines = [json.loads(x) for x in (tmp_path / "e.log").read_text().splitlines()]
    assert sorted(x["status"] for x in lines) == [200, 400, 409]


def test_nothing_lost_with_30_percent_drops(tmp_path):
    service = make(tmp_path, drop_rate=0.3, safe=False)
    for i in range(300):
        service.submit(str(i), GOOD)
    while len(service.latencies) < 300:
        pass
    assert service.store.count_finished() == 300
    assert service.retries > 0
    service.close()


def test_failed_request_is_recovered(tmp_path):
    first = make(tmp_path, drop_rate=1.0, max_tries=2)
    first.submit("a", GOOD)
    first.close()
    assert first.errors == 1

    second = make(tmp_path)
    assert second.store.risk("a") is None
    assert second.recover() == 1
    while not second.latencies:
        pass
    assert 0 < second.store.risk("a") < 1
    assert second.store.risk("missing") is None
    second.close()