"""Unit tests for kestrel.calculator."""

import pytest

from kestrel.calculator import add, subtract, multiply, divide, power, calculate


# ---------------------------------------------------------------------------
# Individual helpers
# ---------------------------------------------------------------------------

def test_add():
    assert add(2, 3) == 5.0
    assert add(-1, 1) == 0.0


def test_subtract():
    assert subtract(10, 4) == 6.0
    assert subtract(0, 5) == -5.0


def test_multiply():
    assert multiply(3, 4) == 12.0
    assert multiply(-2, 5) == -10.0


def test_divide():
    assert divide(10, 2) == 5.0
    assert divide(1, 4) == 0.25


def test_divide_by_zero():
    with pytest.raises(ValueError, match="[Zz]ero"):
        divide(7, 0)


def test_power():
    assert power(2, 10) == 1024.0
    assert power(3, 0) == 1.0
    assert power(9, 0.5) == pytest.approx(3.0)


# ---------------------------------------------------------------------------
# calculate() — expression parser
# ---------------------------------------------------------------------------

def test_calculate_addition():
    assert calculate("1 + 2") == 3.0


def test_calculate_operator_precedence():
    assert calculate("3 + 4 * 2") == 11.0


def test_calculate_parentheses():
    assert calculate("(3 + 4) * 2") == 14.0


def test_calculate_power():
    assert calculate("2 ** 10") == 1024.0


def test_calculate_unary_minus():
    assert calculate("-3 + 5") == 2.0


def test_calculate_float():
    assert calculate("1.5 * 2") == 3.0


def test_calculate_division_by_zero():
    with pytest.raises(ValueError, match="[Zz]ero"):
        calculate("10 / 0")


def test_calculate_invalid_expression():
    with pytest.raises(ValueError):
        calculate("2 +* 3")


def test_calculate_unsupported_function():
    with pytest.raises(ValueError):
        calculate("abs(-5)")
