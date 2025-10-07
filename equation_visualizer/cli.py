from __future__ import annotations

import argparse
from typing import Tuple

import matplotlib

# Use a non-interactive backend for safety when saving
matplotlib.use("Agg")

from equation_visualizer.visualization import plot_expression, plot_expressions
from equation_visualizer.data import sample_function, dataframe_to_csv


def _parse_domain(domain_str: str) -> Tuple[float, float]:
    try:
        a, b = domain_str.split(",")
        return float(a), float(b)
    except Exception:
        raise argparse.ArgumentTypeError("domain must be in the form a,b (e.g., -5,5)")


def main():
    parser = argparse.ArgumentParser(description="Equation Visualizer CLI")
    parser.add_argument("--expr", action="append", help="Expression in terms of x, e.g., 'sin(x) + x^2'. Can be specified multiple times for multi-equation plots.")
    parser.add_argument("--label", action="append", help="Optional label for each expression. Must match number of --expr arguments.")
    parser.add_argument("--domain", type=_parse_domain, default=(-5.0, 5.0), help="Plot domain as a,b")
    parser.add_argument("--points", type=int, default=1001, help="Number of sample points")
    parser.add_argument("--approx", choices=["none", "taylor"], default="none", help="Approximation to overlay (only for single expression mode)")
    parser.add_argument("--order", type=int, default=5, help="Approximation order (for taylor)")
    parser.add_argument("--around", type=float, default=0.0, help="Approximation expansion point")
    parser.add_argument("--error", action="store_true", help="Show absolute error curve if approx provided (only for single expression mode)")
    parser.add_argument("--save", type=str, default=None, help="Path to save the plot (PNG). If not set, show visually")
    parser.add_argument("--csv", type=str, default=None, help="Path to export sampled data as CSV (only for single expression mode)")
    parser.add_argument("--title", type=str, default=None, help="Optional title for the plot")

    args = parser.parse_args()

    if not args.expr:
        parser.error("At least one --expr argument is required")

    # Multi-expression mode
    if len(args.expr) > 1:
        if args.csv:
            print("Warning: --csv is ignored in multi-expression mode")
        if args.approx != "none":
            print("Warning: --approx is ignored in multi-expression mode")
        if args.error:
            print("Warning: --error is ignored in multi-expression mode")

        fig, ax = plot_expressions(
            args.expr,
            var="x",
            domain=args.domain,
            num_points=args.points,
            labels=args.label,
            show=not bool(args.save),
            title=args.title,
        )
    else:
        # Single expression mode (backward compatible)
        approx = None if args.approx == "none" else args.approx

        if args.csv:
            df = sample_function(
                args.expr[0],
                var="x",
                domain=args.domain,
                num_points=args.points,
                approx=approx,
                approx_order=args.order,
                approx_around=args.around,
            )
            dataframe_to_csv(df, args.csv)

        # Plot
        fig, ax = plot_expression(
            args.expr[0],
            var="x",
            domain=args.domain,
            num_points=args.points,
            approx=approx,
            approx_order=args.order,
            approx_around=args.around,
            show_error=args.error and approx is not None,
            show=not bool(args.save),
        )

        if args.title:
            ax.set_title(args.title)

    if args.save:
        fig.savefig(args.save, dpi=150, bbox_inches="tight")
        print(f"Plot saved to {args.save}")


if __name__ == "__main__":
    main()
