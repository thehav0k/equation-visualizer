from __future__ import annotations

from typing import Callable, Dict, Iterable, List, Optional, Union

import sympy as sp

# Default symbols commonly used throughout the project
DEFAULT_SYMBOLS = sp.symbols("x y z")
_SYMBOL_MAP = {s.name: s for s in DEFAULT_SYMBOLS}

# Whitelist of safe SymPy names to expose to sympify
_SAFE_FUNCS = {
    # Elementary functions
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "asin": sp.asin,
    "acos": sp.acos,
    "atan": sp.atan,
    "sinh": sp.sinh,
    "cosh": sp.cosh,
    "tanh": sp.tanh,
    "exp": sp.exp,
    "log": sp.log,
    "ln": sp.log,
    "sqrt": sp.sqrt,
    "abs": sp.Abs,
    "Abs": sp.Abs,
    "sign": sp.sign,
    # Constants
    "pi": sp.pi,
    "E": sp.E,
}

_SAFE_NAMES = {**_SYMBOL_MAP, **_SAFE_FUNCS}

ExprLike = Union[str, sp.Expr]


def _ensure_symbol(var: Union[str, sp.Symbol] = "x") -> sp.Symbol:
    if isinstance(var, sp.Symbol):
        return var
    return _SYMBOL_MAP.get(var, sp.Symbol(var))


def parse_expression(expr: ExprLike, symbols: Optional[Dict[str, sp.Symbol]] = None) -> sp.Expr:
    """
    Parse a string or return the sympy expression directly.

    - Allows only whitelisted functions/constants and provided symbols.
    - Accepts user-friendly power operator '^' and converts to '**'.
    - Raises ValueError for invalid expressions.
    """
    if isinstance(expr, sp.Expr):
        return expr

    s = str(expr)
    # user-friendly: convert caret power to Python power
    if "^" in s:
        s = s.replace("^", "**")

    local_dict = {**_SAFE_NAMES}
    if symbols:
        # ensure symbols are SymPy symbols
        local_dict.update({k: (v if isinstance(v, sp.Symbol) else sp.Symbol(k)) for k, v in symbols.items()})

    try:
        return sp.sympify(s, locals=local_dict)
    except Exception as e:
        raise ValueError(f"Failed to parse expression: {expr}. Error: {e}")


def simplify_expr(expr: ExprLike) -> sp.Expr:
    return sp.simplify(parse_expression(expr))


def expand_expr(expr: ExprLike) -> sp.Expr:
    return sp.expand(parse_expression(expr))


def differentiate_expr(expr: ExprLike, var: Union[str, sp.Symbol] = "x", order: int = 1) -> sp.Expr:
    var = _ensure_symbol(var)
    expr_sym = parse_expression(expr)
    return sp.diff(expr_sym, var, order)


def solve_real_roots(expr: ExprLike, var: Union[str, sp.Symbol] = "x") -> List[float]:
    """
    Solve expr = 0 for real roots in the given variable.
    Tries symbolic solveset, then falls back to numeric for polynomials.
    """
    var = _ensure_symbol(var)
    e = parse_expression(expr)
    try:
        solset = sp.solveset(e, var, domain=sp.S.Reals)
        # Handle FiniteSet or ConditionSet
        if isinstance(solset, sp.FiniteSet):
            return [float(s.evalf()) for s in solset]
        # For Interval/Union, we cannot list infinite roots safely
    except Exception:
        pass

    # Polynomial fallback
    try:
        poly = sp.Poly(e, var)
        roots = [r for r in poly.nroots() if abs(sp.im(r)) < 1e-12]
        return [float(sp.re(r)) for r in roots]
    except Exception:
        return []


def to_numeric(
    expr: ExprLike,
    vars: Union[str, sp.Symbol, Iterable[Union[str, sp.Symbol]]] = "x",
    modules: Optional[Iterable] = None,
) -> Callable:
    """
    Convert a SymPy expression to a fast numeric function using numpy.

    - vars: single variable or an iterable of variables
    - returns: a callable f(*args) -> np.ndarray
    """
    e = parse_expression(expr)
    if isinstance(vars, (str, sp.Symbol)):
        vars = [_ensure_symbol(vars)]
    else:
        vars = [_ensure_symbol(v) for v in vars]

    modules = modules or ["numpy"]
    f = sp.lambdify(vars, e, modules=modules)
    return f
