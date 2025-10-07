"""
Command-line interface for equation solving with step-by-step solutions and visualization.
"""

from __future__ import annotations

import argparse
import sys

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for saving

from equation_visualizer.solvers import (
    solve_equation,
    solve_linear_system,
    solve_polynomial,
)
from equation_visualizer.solver_visualization import (
    visualize_polynomial_solution,
    visualize_linear_system_2d,
    visualize_linear_system_3d,
    visualize_quadratic_geometry,
)


def main():
    parser = argparse.ArgumentParser(
        description="Equation Solver CLI - Solve linear systems and polynomial equations with step-by-step solutions",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Solve a quadratic equation
  python -m equation_visualizer.solver_cli --equation "x^2 - 5*x + 6 = 0" --save quadratic.png
  
  # Solve a linear system (2x2)
  python -m equation_visualizer.solver_cli --system "2*x + y = 5" "x - y = 1" --save system2d.png
  
  # Solve a cubic equation
  python -m equation_visualizer.solver_cli --equation "x^3 - 6*x^2 + 11*x - 6 = 0" --polynomial
  
  # Solve a 3D linear system
  python -m equation_visualizer.solver_cli --system "x + y + z = 6" "2*x - y + z = 3" "x + 2*y - z = 2" --save system3d.png
        """
    )

    # Input options
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument("--equation", type=str, help="Single equation to solve (e.g., 'x^2 - 4 = 0')")
    input_group.add_argument("--system", nargs="+", help="System of linear equations (e.g., '2*x + y = 5' 'x - y = 1')")

    # Solver options
    parser.add_argument("--variable", type=str, help="Variable to solve for (auto-detected if not specified)")
    parser.add_argument("--polynomial", action="store_true", help="Force polynomial solver (shows more details)")
    parser.add_argument("--domain", type=str, default=None, help="Plot domain as 'min,max' (e.g., '-10,10')")

    # Output options
    parser.add_argument("--save", type=str, help="Save visualization to file (PNG)")
    parser.add_argument("--no-viz", action="store_true", help="Skip visualization (only show solution steps)")
    parser.add_argument("--steps-only", action="store_true", help="Only show solution steps (no visualization)")
    parser.add_argument("--geometry", action="store_true", help="For quadratic: show geometric visualization with vertex")

    args = parser.parse_args()

    # Parse domain
    domain = None
    if args.domain:
        try:
            parts = args.domain.split(",")
            domain = (float(parts[0]), float(parts[1]))
        except:
            print(f"Warning: Invalid domain '{args.domain}', using auto domain")

    # Solve the equation(s)
    if args.system:
        # Linear system
        print("=" * 70)
        print("SOLVING LINEAR SYSTEM")
        print("=" * 70)

        solution = solve_linear_system(args.system)
        print(solution)

        if not args.steps_only and not args.no_viz and solution.solutions:
            num_vars = len(solution.solutions)

            if num_vars == 2:
                print("\n📊 Generating 2D visualization...")
                try:
                    fig, ax = visualize_linear_system_2d(
                        solution,
                        args.system,
                        domain=domain or (-10, 10),
                        show=not bool(args.save)
                    )
                    if args.save:
                        fig.savefig(args.save, dpi=150, bbox_inches="tight")
                        print(f"✓ Visualization saved to {args.save}")
                except Exception as e:
                    print(f"⚠ Could not create 2D visualization: {e}")

            elif num_vars == 3:
                print("\n📊 Generating 3D visualization...")
                try:
                    fig, ax = visualize_linear_system_3d(
                        solution,
                        args.system,
                        domain=domain or (-10, 10),
                        show=not bool(args.save)
                    )
                    if args.save:
                        fig.savefig(args.save, dpi=150, bbox_inches="tight")
                        print(f"✓ Visualization saved to {args.save}")
                except Exception as e:
                    print(f"⚠ Could not create 3D visualization: {e}")
            else:
                print(f"\n⚠ Visualization not available for {num_vars} variables")

    else:
        # Single equation
        print("=" * 70)
        print("SOLVING EQUATION")
        print("=" * 70)

        if args.polynomial:
            solution = solve_polynomial(args.equation, args.variable)
        else:
            solution = solve_equation(args.equation, args.variable)

        print(solution)

        if not args.steps_only and not args.no_viz and solution.solutions:
            # Determine visualization type
            is_quadratic = "Quadratic" in solution.equation_type
            is_polynomial = "Polynomial" in solution.equation_type or "Linear Polynomial" in solution.equation_type

            if is_quadratic and args.geometry:
                print("\n📊 Generating geometric visualization...")
                try:
                    fig, ax = visualize_quadratic_geometry(
                        solution,
                        domain=domain,
                        show=not bool(args.save)
                    )
                    if args.save:
                        fig.savefig(args.save, dpi=150, bbox_inches="tight")
                        print(f"✓ Visualization saved to {args.save}")
                except Exception as e:
                    print(f"⚠ Could not create geometric visualization: {e}")

            elif is_polynomial or is_quadratic:
                print("\n📊 Generating polynomial visualization...")
                try:
                    fig, ax = visualize_polynomial_solution(
                        solution,
                        domain=domain,
                        show=not bool(args.save)
                    )
                    if args.save:
                        fig.savefig(args.save, dpi=150, bbox_inches="tight")
                        print(f"✓ Visualization saved to {args.save}")
                except Exception as e:
                    print(f"⚠ Could not create visualization: {e}")
            else:
                print("\n⚠ Visualization not available for this equation type")


if __name__ == "__main__":
    main()

