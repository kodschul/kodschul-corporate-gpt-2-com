"""Simple arithmetic calculator for KestrelGPT.

Individual helpers:
    add(a, b), subtract(a, b), multiply(a, b), divide(a, b), power(a, b),
    modulo(a, b), sqrt(a)

Safe expression parser (no raw eval):
    calculate("3 + 4 ** 2")  -> 19.0
    calculate("10 % 3")      -> 1.0
"""

from __future__ import annotations

import ast
import math
import operator
from typing import Union

Number = Union[int, float]

# ---------------------------------------------------------------------------
# Individual operation helpers
# ---------------------------------------------------------------------------

def add(a: Number, b: Number) -> float:
    """Return the sum of *a* and *b*.

    Args:
        a (Number): First operand.
        b (Number): Second operand.

    Returns:
        float: The result of a + b.

    Example::

        add(2, 3)   # 5.0
        add(-1, 1)  # 0.0
    """
    return float(a + b)


def subtract(a: Number, b: Number) -> float:
    """Return the difference of *a* and *b*.

    Args:
        a (Number): Minuend.
        b (Number): Subtrahend.

    Returns:
        float: The result of a - b.

    Example::

        subtract(10, 4)  # 6.0
        subtract(0, 5)   # -5.0
    """
    return float(a - b)


def multiply(a: Number, b: Number) -> float:
    """Return the product of *a* and *b*.

    Args:
        a (Number): First factor.
        b (Number): Second factor.

    Returns:
        float: The result of a * b.

    Example::

        multiply(3, 4)   # 12.0
        multiply(-2, 5)  # -10.0
    """
    return float(a * b)


def divide(a: Number, b: Number) -> float:
    """Return the quotient of *a* divided by *b*.

    Args:
        a (Number): Dividend.
        b (Number): Divisor.

    Returns:
        float: The result of a / b.

    Raises:
        ValueError: If *b* is zero.

    Example::

        divide(10, 2)  # 5.0
        divide(1, 4)   # 0.25
    """
    if b == 0:
        raise ValueError("Division by zero is not allowed.")
    return float(a / b)


def power(a: Number, b: Number) -> float:
    """Return *a* raised to the power of *b*.

    Args:
        a (Number): Base.
        b (Number): Exponent.

    Returns:
        float: The result of a ** b.

    Raises:
        ValueError: For negative base with a fractional exponent (complex result),
            or if the exponent magnitude exceeds 1000.

    Example::

        power(2, 10)   # 1024.0
        power(9, 0.5)  # 3.0
    """
    if isinstance(b, float) and not b.is_integer() and a < 0:
        raise ValueError("Negative base with a fractional exponent yields a complex number.")
    if abs(b) > 1_000:
        raise ValueError("Exponent magnitude exceeds the allowed limit of 1000.")
    return float(a ** b)


def modulo(a: Number, b: Number) -> float:
    """Return the remainder of *a* divided by *b*.

    Args:
        a (Number): Dividend.
        b (Number): Divisor.

    Returns:
        float: The result of a % b.

    Raises:
        ValueError: If *b* is zero.

    Example::

        modulo(10, 3)  # 1.0
        modulo(7, 2)   # 1.0
    """
    if b == 0:
        raise ValueError("Modulo by zero is not allowed.")
    return float(a % b)


def sqrt(a: Number) -> float:
    """Return the square root of *a*.

    Args:
        a (Number): The radicand. Must be non-negative.

    Returns:
        float: The non-negative square root of *a*.

    Raises:
        ValueError: If *a* is negative.

    Example::

        sqrt(9)    # 3.0
        sqrt(2.0)  # 1.4142135623730951
    """
    if a < 0:
        raise ValueError("Square root of a negative number is not allowed.")
    return math.sqrt(a)


# ---------------------------------------------------------------------------
# Safe expression parser
# ---------------------------------------------------------------------------

_ALLOWED_OPS = {
    ast.Add:  operator.add,
    ast.Sub:  operator.sub,
    ast.Mult: operator.mul,
    ast.Div:  operator.truediv,
    ast.Mod:  operator.mod,
    ast.Pow:  operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def _eval_node(node: ast.AST) -> float:
    if (
        isinstance(node, ast.Constant)
        and isinstance(node.value, (int, float))
        and not isinstance(node.value, bool)  # bool is a subclass of int — block True/False
    ):
        return float(node.value)

    if isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in _ALLOWED_OPS:
            raise ValueError(f"Unsupported operator: {op_type.__name__}")
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        if op_type is ast.Div and right == 0:
            raise ValueError("Division by zero is not allowed.")
        if op_type is ast.Mod and right == 0:
            raise ValueError("Modulo by zero is not allowed.")
        if op_type is ast.Pow and abs(right) > 1_000:
            raise ValueError(f"Exponent magnitude {right} exceeds the allowed limit of 1000.")
        return float(_ALLOWED_OPS[op_type](left, right))

    if isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in _ALLOWED_OPS:
            raise ValueError(f"Unsupported unary operator: {op_type.__name__}")
        return float(_ALLOWED_OPS[op_type](_eval_node(node.operand)))

    raise ValueError(f"Unsupported expression element: {ast.dump(node)}")


def calculate(expression: str) -> float:
    """Evaluate an arithmetic expression string and return the result as float.

    Supported operators: ``+``, ``-``, ``*``, ``/``, ``%``, ``**`` and parentheses.
    Uses :mod:`ast` for safe parsing — no raw ``eval()``.

    Args:
        expression (str): A valid arithmetic expression, e.g. ``"3 + 4 * 2"``.

    Returns:
        float: The evaluated result.

    Raises:
        ValueError: For invalid expressions, unsupported constructs, or
            division / modulo by zero.

    Example::

        calculate("3 + 4 * 2")     # 11.0
        calculate("2 ** 10")        # 1024.0
        calculate("(1 + 2) * 3")   # 9.0
        calculate("10 % 3")         # 1.0
    """
    try:
        tree = ast.parse(expression.strip(), mode="eval")
    except SyntaxError as exc:
        raise ValueError(f"Invalid expression: {expression!r}") from exc

    return _eval_node(tree.body)
