from __future__ import annotations

from typing import Callable, List, Optional, Tuple, Union

import numpy as np
import sympy as sp

from .core import to_numeric, parse_expression, _ensure_symbol
from .approximations import taylor_polynomial

ExprLike = Union[str, sp.Expr]


def _to_callable(expr: Union[ExprLike, Callable], var: Union[str, sp.Symbol] = "x") -> Callable:
    if callable(expr):
        return expr
    e = parse_expression(expr)
    v = _ensure_symbol(var)
    return to_numeric(e, v)


def plot_expression(
    expr: ExprLike,
    var: Union[str, sp.Symbol] = "x",
    domain: Tuple[float, float] = (-5.0, 5.0),
    num_points: int = 1000,
    approx: Optional[Union[ExprLike, Callable, str]] = None,
    approx_order: int = 5,
    approx_around: float = 0.0,
    show_error: bool = False,
    ax=None,
    show: bool = True,
):
    """
    Plot `expr` over `domain`. Optionally overlay an approximation and error.

    - approx: None | 'taylor' | ExprLike | Callable
    - Returns (fig, ax) for further customization.
    """
    import matplotlib.pyplot as plt

    v = _ensure_symbol(var)
    f = _to_callable(expr, v)

    x = np.linspace(domain[0], domain[1], int(num_points))
    try:
        y = f(x)
    except Exception:
        # Try elementwise mapping as fallback
        y = np.array([f(xi) for xi in x], dtype=float)

    if ax is None:
        fig, ax = plt.subplots(1, 1, figsize=(7, 4))
    else:
        fig = ax.figure

    ax.plot(x, y, label="exact", linewidth=2)

    y_approx = None
    if approx is not None:
        if isinstance(approx, str) and approx.lower() == "taylor":
            approx_expr = taylor_polynomial(expr, v, order=approx_order, around=approx_around)
            g = _to_callable(approx_expr, v)
        else:
            g = _to_callable(approx, v)
        try:
            y_approx = g(x)
        except Exception:
            y_approx = np.array([g(xi) for xi in x], dtype=float)
        ax.plot(x, y_approx, label="approx", linestyle="--", linewidth=2)

    if show_error and y_approx is not None:
        ax.plot(x, np.abs(y - y_approx), label="|error|", linestyle=":", color="tab:red")

    ax.set_xlabel(str(v))
    ax.set_ylabel("f(x)")
    ax.grid(True, alpha=0.25)
    ax.legend()

    if show:
        plt.tight_layout()
        plt.show()

    return fig, ax


def plot_expressions(
    expressions: List[ExprLike],
    var: Union[str, sp.Symbol] = "x",
    domain: Tuple[float, float] = (-5.0, 5.0),
    num_points: int = 1000,
    labels: Optional[List[str]] = None,
    colors: Optional[List[str]] = None,
    linestyles: Optional[List[str]] = None,
    ax=None,
    show: bool = True,
    title: Optional[str] = None,
):
    """
    Plot multiple expressions on the same axes.

    - expressions: List of expressions to plot
    - labels: Optional custom labels (defaults to the expression strings)
    - colors: Optional custom colors (defaults to matplotlib's color cycle)
    - linestyles: Optional custom line styles (defaults to solid lines)
    - Returns (fig, ax) for further customization.
    """
    import matplotlib.pyplot as plt

    if not expressions:
        raise ValueError("expressions list cannot be empty")

    v = _ensure_symbol(var)
    x = np.linspace(domain[0], domain[1], int(num_points))

    if ax is None:
        fig, ax = plt.subplots(1, 1, figsize=(9, 5))
    else:
        fig = ax.figure

    # Default labels to expression strings if not provided
    if labels is None:
        labels = [str(expr) for expr in expressions]

    if len(labels) < len(expressions):
        # Pad with default labels
        labels.extend([f"expr_{i}" for i in range(len(labels), len(expressions))])

    # Plot each expression
    for i, expr in enumerate(expressions):
        f = _to_callable(expr, v)
        try:
            y = f(x)
        except Exception:
            # Try elementwise mapping as fallback
            y = np.array([f(xi) for xi in x], dtype=float)

        plot_kwargs = {
            "label": labels[i],
            "linewidth": 2,
        }

        if colors and i < len(colors):
            plot_kwargs["color"] = colors[i]

        if linestyles and i < len(linestyles):
            plot_kwargs["linestyle"] = linestyles[i]

        ax.plot(x, y, **plot_kwargs)

    ax.set_xlabel(str(v))
    ax.set_ylabel("f(x)")
    ax.grid(True, alpha=0.25)
    ax.legend()

    if title:
        ax.set_title(title)

    if show:
        plt.tight_layout()
        plt.show()

    return fig, ax


def interactive_notebook(
    default_expr: str = "exp(x)",
    var: Union[str, sp.Symbol] = "x",
    default_domain: Tuple[float, float] = (-3.0, 3.0),
    default_order: int = 5,
):
    """
    Build an interactive widget for exploring expressions and Taylor approximations.

    Returns a container widget (requires Jupyter + ipywidgets) or raises ImportError.
    """
    try:
        import ipywidgets as widgets
        from ipywidgets import HBox, VBox
        from IPython.display import display, clear_output
        import matplotlib.pyplot as plt
    except Exception as e:
        raise ImportError("interactive_notebook requires Jupyter + ipywidgets to be installed.") from e

    expr_in = widgets.Text(value=default_expr, description="f(x)=", layout=dict(width="400px"))
    dom = widgets.FloatRangeSlider(
        value=default_domain,
        min=-20.0,
        max=20.0,
        step=0.1,
        description="domain",
        continuous_update=False,
        readout_format=".1f",
    )
    order = widgets.IntSlider(value=default_order, min=0, max=30, step=1, description="order")
    around = widgets.FloatSlider(value=0.0, min=-5.0, max=5.0, step=0.1, description="around")
    show_err = widgets.Checkbox(value=True, description="show error")

    out = widgets.Output()

    def _render(*_):
        with out:
            clear_output(wait=True)
            fig, ax = plot_expression(
                expr_in.value,
                var=var,
                domain=(dom.value[0], dom.value[1]),
                approx="taylor",
                approx_order=int(order.value),
                approx_around=float(around.value),
                show_error=bool(show_err.value),
                show=False,
            )
            plt.tight_layout()
            display(fig)
            plt.close(fig)

    expr_in.observe(_render, names="value")
    dom.observe(_render, names="value")
    order.observe(_render, names="value")
    around.observe(_render, names="value")
    show_err.observe(_render, names="value")

    _render()

    controls = VBox([expr_in, HBox([dom]), HBox([order, around, show_err])])
    ui = VBox([controls, out])
    return ui
