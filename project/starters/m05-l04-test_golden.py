# Starter Lab 5.4 – kopieren nach: playground/test_golden.py
"""Lab 5.4: Golden Set als pytest-Test (Regressions-Suite). Start: pytest -q test_golden.py"""

from eval_golden import THRESHOLDS, evaluate
from kestrel.settings import load_config


def test_golden_set_erreicht_schwellenwerte():
    metrics = evaluate(load_config())
    for key, threshold in THRESHOLDS.items():
        assert metrics[key] >= threshold, f"{key} = {metrics[key]} unter {threshold}"
