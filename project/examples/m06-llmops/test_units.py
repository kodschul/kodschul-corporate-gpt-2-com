"""Tests für units.py (Lab 3.1, vom Coding-Agenten erzeugt)."""

import pytest

from units import km_to_m, kmh_to_ms, m_to_km, ms_to_kmh


def test_km_und_m():
    assert km_to_m(1.5) == 1500
    assert m_to_km(250) == 0.25


def test_geschwindigkeit():
    assert kmh_to_ms(43.2) == pytest.approx(12.0)
    assert ms_to_kmh(12) == pytest.approx(43.2)


def test_hin_und_zurueck():
    assert m_to_km(km_to_m(7.3)) == pytest.approx(7.3)
