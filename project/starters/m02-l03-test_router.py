# Starter Lab 2.3 – kopieren nach: playground/test_router.py
"""Lab 2.3: Tests für den Router. Start: pytest test_router.py"""

import pytest

from router import PolicyError, route


def test_intern_darf_in_die_cloud():
    assert route("intern") == "cloud"


def test_vertraulich_bleibt_lokal():
    assert route("vertraulich") == "local"


def test_geheim_wird_abgelehnt():
    with pytest.raises(PolicyError):
        route("geheim")
