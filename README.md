# ai501-m2-clinic - Predicts the chance that a patient misses an appointment (made-up data only).

This project builds a small service that predicts the chance a patient will miss a clinic appointment. All data is made up — no real patient records are used. The model is logistic regression trained on 4,000 invented appointments and tested on 2,000 separate ones. It improved on the baseline Brier score by 17% overall, with a larger gain for rural patients (21.4%) where the baseline was furthest off. The service saves every accepted request to SQLite before processing it, so work can be recovered if the program stops suddenly. In load tests with safe saving on, the service handled about 250 requests per second with no lost requests. All 16 tests passed with 100% statement coverage.

## Run with Docker
    docker compose up --build

## Run without Docker (Python 3.11)
    pip install pytest pytest-cov
    python train.py
    python main.py
    python crash_demo.py crash
    python crash_demo.py recover
    python -m pytest --cov=clinic
    python load_test.py
