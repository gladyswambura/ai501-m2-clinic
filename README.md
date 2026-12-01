# ai501-m2-clinic

Predicts the chance that a patient misses an appointment (made-up data only).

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