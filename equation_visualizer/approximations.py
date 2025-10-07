from __future__ import annotations

from typing import Union

import sympy as sp

from .core import parse_expression, _ensure_symbol

ExprLike = Union[str, sp.Expr]


def taylor_polynomial(
    expr: ExprLike,
    var: Union[str, sp.Symbol] = "x",
    order: int = 5,
    around: Union[int, float, sp.Number] = 0,
) -> sp.Expr:
    """
    Return the truncated Taylor polynomial of `expr` around `around` up to given `order`.

    - order n returns polynomial including terms up to (var-around)^n.
    - Removes the big-O term.
    """
    v = _ensure_symbol(var)
    e = parse_expression(expr)
    try:
        series = sp.series(e, v, around, order + 1)  # series up to order inclusive
        poly = sp.expand(series.removeO())
        return poly
    except Exception:
        # Fallback: manual sum of derivatives
        poly = 0
        for k in range(order + 1):
            dk = sp.diff(e, v, k).subs(v, around)
            term = dk / sp.factorial(k) * (v - around) ** k
            poly += term
        return sp.expand(poly)

