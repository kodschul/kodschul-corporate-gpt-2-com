"""Einheitenumrechnung für Missionsdaten (Lab 3.1, vom Coding-Agenten erzeugt und geprüft)."""


def km_to_m(km: float) -> float:
    """Kilometer in Meter."""
    return km * 1000


def m_to_km(m: float) -> float:
    """Meter in Kilometer."""
    return m / 1000


def kmh_to_ms(kmh: float) -> float:
    """Kilometer pro Stunde in Meter pro Sekunde."""
    return kmh / 3.6


def ms_to_kmh(ms: float) -> float:
    """Meter pro Sekunde in Kilometer pro Stunde."""
    return ms * 3.6
