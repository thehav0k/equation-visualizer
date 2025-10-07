from __future__ import annotations

from typing import Callable, Optional, Tuple, Union

import numpy as np
import pandas as pd
import sympy as sp

from .core import parse_expression, to_numeric, _ensure_symbol
from .approximations import taylor_polynomial

ExprLike = Union[str, sp.Expr]


def sample_function(
    expr: ExprLike,
    var: Union[str, sp.Symbol] = "x",
    domain: Tuple[float, float] = (-5.0, 5.0),
    num_points: int = 201,
    approx: Optional[Union[str, ExprLike, Callable]] = None,
    approx_order: int = 5,
    approx_around: float = 0.0,
) -> pd.DataFrame:
    """
    Sample expression over domain, returning a DataFrame with columns:
      - x, y_exact, (optional) y_approx, (optional) error

    - approx: None | 'taylor' | callable | ExprLike
    """
    v = _ensure_symbol(var)
    e = parse_expression(expr)
    f = to_numeric(e, v)

    x = np.linspace(domain[0], domain[1], int(num_points))

    try:
        y = f(x)
    except Exception:
        y = np.array([f(xi) for xi in x], dtype=float)

    data = {"x": x, "y_exact": np.asarray(y, dtype=float)}

    if approx is not None:
        if isinstance(approx, str) and approx.lower() == "taylor":
            aexpr = taylor_polynomial(e, v, order=approx_order, around=approx_around)
            g = to_numeric(aexpr, v)
        else:
            if callable(approx):
                g = approx
            else:
                g = to_numeric(parse_expression(approx), v)
        try:
            ya = g(x)
        except Exception:
            ya = np.array([g(xi) for xi in x], dtype=float)
        ya = np.asarray(ya, dtype=float)
        data["y_approx"] = ya
        data["error"] = np.abs(data["y_exact"] - ya)

    return pd.DataFrame(data)


def dataframe_to_csv(df: pd.DataFrame, path: str) -> None:
    df.to_csv(path, index=False)

