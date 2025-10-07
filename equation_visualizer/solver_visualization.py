from __future__ import annotations

from typing import Dict, List, Optional, Tuple, Union
import numpy as np
import sympy as sp
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

from .solvers import Solution


def visualize_polynomial_solution(
    solution: Solution,
    domain: Optional[Tuple[float, float]] = None,
    num_points: int = 1000,
    show: bool = True,
) -> Tuple[plt.Figure, plt.Axes]:
    """
    Visualize polynomial equation solution with roots marked.

    Args:
        solution: Solution object from solve_polynomial
        domain: x-axis range (auto-computed if None)
        num_points: Number of points for plotting
        show: Whether to display the plot

    Returns:
        (fig, ax) tuple
    """
    from .core import to_numeric

    # Get the variable and polynomial from solution
    if not solution.solutions:
        raise ValueError("No solutions to visualize")

    variable = list(solution.solutions.keys())[0]
    solutions_list = solution.solutions[variable]
    if not isinstance(solutions_list, list):
        solutions_list = [solutions_list]

    # Get the polynomial expression from steps
    poly_expr = None
    for step in solution.steps:
        if step.expression is not None and variable in step.expression.free_symbols:
            poly_expr = step.expression
            break

    if poly_expr is None:
        raise ValueError("Could not extract polynomial expression from solution")

    # Compute domain if not provided
    if domain is None:
        real_sols = [complex(s) for s in solutions_list if abs(sp.im(s)) < 1e-10]
        if real_sols:
            real_vals = [s.real for s in real_sols]
            min_x = min(real_vals) - 2
            max_x = max(real_vals) + 2
            domain = (min_x, max_x)
        else:
            domain = (-10, 10)

    # Create plot
    fig, ax = plt.subplots(1, 1, figsize=(10, 6))

    # Plot the polynomial
    f = to_numeric(poly_expr, variable)
    x = np.linspace(domain[0], domain[1], num_points)

    try:
        y = f(x)
    except Exception:
        y = np.array([f(xi) for xi in x], dtype=float)

    ax.plot(x, y, 'b-', linewidth=2, label=f'f({variable})')
    ax.axhline(y=0, color='k', linestyle='--', alpha=0.3, linewidth=1)
    ax.grid(True, alpha=0.3)

    # Mark real solutions
    real_solutions = []
    complex_solutions = []

    for sol in solutions_list:
        try:
            sol_complex = complex(sol)
            if abs(sol_complex.imag) < 1e-10:
                real_solutions.append(sol_complex.real)
            else:
                complex_solutions.append(sol_complex)
        except:
            # Symbolic solution, try to evaluate
            try:
                sol_val = complex(sol.evalf())
                if abs(sol_val.imag) < 1e-10:
                    real_solutions.append(sol_val.real)
                else:
                    complex_solutions.append(sol_val)
            except:
                pass

    # Plot real roots
    if real_solutions:
        for root in real_solutions:
            ax.plot(root, 0, 'ro', markersize=10, zorder=5)
            ax.annotate(f'{variable}={root:.3f}',
                       xy=(root, 0),
                       xytext=(root, -0.1 * (max(y) - min(y))),
                       ha='center',
                       fontsize=9,
                       bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7))

    ax.set_xlabel(str(variable), fontsize=12)
    ax.set_ylabel(f'f({variable})', fontsize=12)
    ax.set_title(f'{solution.equation_type}: {len(real_solutions)} real root(s), {len(complex_solutions)} complex root(s)',
                 fontsize=14, fontweight='bold')
    ax.legend(fontsize=10)

    # Add text box with solutions
    solution_text = "Solutions:\n"
    for i, sol in enumerate(solutions_list[:5], 1):  # Show first 5
        try:
            sol_val = complex(sol.evalf())
            if abs(sol_val.imag) < 1e-10:
                solution_text += f"{variable}_{i} = {sol_val.real:.6f}\n"
            else:
                solution_text += f"{variable}_{i} = {sol_val.real:.4f} + {sol_val.imag:.4f}i\n"
        except:
            solution_text += f"{variable}_{i} = {sp.simplify(sol)}\n"

    ax.text(0.02, 0.98, solution_text, transform=ax.transAxes,
            fontsize=9, verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

    plt.tight_layout()

    if show:
        plt.show()

    return fig, ax


def visualize_linear_system_2d(
    solution: Solution,
    equations_str: List[str],
    domain: Tuple[float, float] = (-10, 10),
    num_points: int = 500,
    show: bool = True,
) -> Tuple[plt.Figure, plt.Axes]:
    """
    Visualize 2D linear system (2 equations, 2 variables).

    Args:
        solution: Solution object from solve_linear_system
        equations_str: Original equation strings for parsing
        domain: Domain for plotting
        num_points: Number of points
        show: Whether to display

    Returns:
        (fig, ax) tuple
    """
    from .core import parse_expression

    if len(solution.solutions) != 2:
        raise ValueError("This visualization requires exactly 2 variables")

    fig, ax = plt.subplots(1, 1, figsize=(10, 8))

    # Get variables
    vars_list = sorted(list(solution.solutions.keys()), key=str)
    x_var, y_var = vars_list[0], vars_list[1]

    # Create meshgrid
    x = np.linspace(domain[0], domain[1], num_points)
    y = np.linspace(domain[0], domain[1], num_points)
    X, Y = np.meshgrid(x, y)

    colors = ['blue', 'red', 'green', 'purple', 'orange']

    # Plot each equation as a line
    for i, eq_str in enumerate(equations_str[:5]):  # Limit to 5 equations
        if '=' in eq_str:
            lhs, rhs = eq_str.split('=')
            lhs_expr = parse_expression(lhs.strip())
            rhs_expr = parse_expression(rhs.strip())
            expr = lhs_expr - rhs_expr
        else:
            expr = parse_expression(eq_str)

        # Convert to function
        from .core import to_numeric
        f = to_numeric(expr, [x_var, y_var])

        try:
            Z = f(X, Y)
            # Plot the contour where equation = 0
            ax.contour(X, Y, Z, levels=[0], colors=colors[i % len(colors)],
                      linewidths=2, label=f'Eq {i+1}')
        except:
            # Fall back to implicit plotting
            pass

    # Mark the solution point
    if solution.solutions and "Unique Solution" in solution.equation_type:
        sol_x = float(solution.solutions[x_var].evalf())
        sol_y = float(solution.solutions[y_var].evalf())

        ax.plot(sol_x, sol_y, 'go', markersize=15, zorder=5,
               label=f'Solution: ({sol_x:.3f}, {sol_y:.3f})')

        # Draw crosshairs
        ax.axvline(x=sol_x, color='green', linestyle='--', alpha=0.3)
        ax.axhline(y=sol_y, color='green', linestyle='--', alpha=0.3)

        # Annotate
        ax.annotate(f'({sol_x:.2f}, {sol_y:.2f})',
                   xy=(sol_x, sol_y),
                   xytext=(sol_x + 1, sol_y + 1),
                   fontsize=12,
                   bbox=dict(boxstyle='round,pad=0.5', facecolor='yellow', alpha=0.9),
                   arrowprops=dict(arrowstyle='->', color='black', lw=2))

    ax.axhline(y=0, color='k', linestyle='-', alpha=0.3, linewidth=0.5)
    ax.axvline(x=0, color='k', linestyle='-', alpha=0.3, linewidth=0.5)
    ax.grid(True, alpha=0.3)
    ax.set_xlabel(str(x_var), fontsize=12)
    ax.set_ylabel(str(y_var), fontsize=12)
    ax.set_title(f'Linear System Visualization - {solution.equation_type}',
                fontsize=14, fontweight='bold')
    ax.legend(fontsize=10)
    ax.set_xlim(domain)
    ax.set_ylim(domain)

    plt.tight_layout()

    if show:
        plt.show()

    return fig, ax


def visualize_linear_system_3d(
    solution: Solution,
    equations_str: List[str],
    domain: Tuple[float, float] = (-10, 10),
    show: bool = True,
) -> Tuple[plt.Figure, plt.Axes]:
    """
    Visualize 3D linear system (3 equations, 3 variables) as planes.

    Args:
        solution: Solution object
        equations_str: Original equation strings
        domain: Domain for plotting
        show: Whether to display

    Returns:
        (fig, ax) tuple
    """
    from mpl_toolkits.mplot3d import Axes3D
    from .core import parse_expression

    if len(solution.solutions) != 3:
        raise ValueError("This visualization requires exactly 3 variables")

    fig = plt.figure(figsize=(12, 10))
    ax = fig.add_subplot(111, projection='3d')

    # Get variables
    vars_list = sorted(list(solution.solutions.keys()), key=str)
    x_var, y_var, z_var = vars_list

    # Create meshgrid
    x = np.linspace(domain[0], domain[1], 50)
    y = np.linspace(domain[0], domain[1], 50)
    X, Y = np.meshgrid(x, y)

    colors = ['blue', 'red', 'green']
    alphas = [0.3, 0.3, 0.3]

    # Plot each equation as a plane
    for i, eq_str in enumerate(equations_str[:3]):
        if '=' in eq_str:
            lhs, rhs = eq_str.split('=')
            lhs_expr = parse_expression(lhs.strip())
            rhs_expr = parse_expression(rhs.strip())
            expr = lhs_expr - rhs_expr
        else:
            expr = parse_expression(eq_str)

        # Solve for z in terms of x and y
        try:
            z_expr = sp.solve(expr, z_var)[0]
            from .core import to_numeric
            f = to_numeric(z_expr, [x_var, y_var])

            Z = np.zeros_like(X)
            for i_x in range(X.shape[0]):
                for i_y in range(X.shape[1]):
                    try:
                        Z[i_x, i_y] = f(X[i_x, i_y], Y[i_x, i_y])
                    except:
                        Z[i_x, i_y] = np.nan

            # Clip extreme values
            Z = np.clip(Z, domain[0] * 2, domain[1] * 2)

            ax.plot_surface(X, Y, Z, alpha=alphas[i], color=colors[i],
                          label=f'Eq {i+1}')
        except:
            pass

    # Mark the solution point
    if solution.solutions and "Unique Solution" in solution.equation_type:
        sol_x = float(solution.solutions[x_var].evalf())
        sol_y = float(solution.solutions[y_var].evalf())
        sol_z = float(solution.solutions[z_var].evalf())

        ax.scatter([sol_x], [sol_y], [sol_z], color='gold', s=200,
                  marker='o', edgecolors='black', linewidths=2,
                  label=f'Solution: ({sol_x:.2f}, {sol_y:.2f}, {sol_z:.2f})')

    ax.set_xlabel(str(x_var), fontsize=12)
    ax.set_ylabel(str(y_var), fontsize=12)
    ax.set_zlabel(str(z_var), fontsize=12)
    ax.set_title(f'3D Linear System - {solution.equation_type}',
                fontsize=14, fontweight='bold')
    ax.legend()

    if show:
        plt.show()

    return fig, ax


def visualize_quadratic_geometry(
    solution: Solution,
    domain: Optional[Tuple[float, float]] = None,
    show: bool = True,
) -> Tuple[plt.Figure, plt.Axes]:
    """
    Visualize quadratic equation with geometric features (vertex, axis of symmetry).

    Args:
        solution: Solution from solve_polynomial (quadratic)
        domain: x-axis range
        show: Whether to display

    Returns:
        (fig, ax) tuple
    """
    if "Quadratic" not in solution.equation_type:
        raise ValueError("This visualization is for quadratic equations only")

    # Get variable and solutions
    variable = list(solution.solutions.keys())[0]
    solutions_list = solution.solutions[variable]
    if not isinstance(solutions_list, list):
        solutions_list = [solutions_list]

    # Get polynomial from steps
    poly_expr = None
    for step in solution.steps:
        if step.expression is not None and variable in step.expression.free_symbols:
            poly_expr = step.expression
            break

    if poly_expr is None:
        raise ValueError("Could not extract polynomial")

    # Extract coefficients (ax^2 + bx + c)
    poly = sp.Poly(poly_expr, variable)
    coeffs = poly.all_coeffs()
    while len(coeffs) < 3:
        coeffs.append(0)
    a, b, c = coeffs[0], coeffs[1], coeffs[2]
    a_val, b_val, c_val = float(a), float(b), float(c)

    # Calculate vertex
    vertex_x = -b_val / (2 * a_val)
    vertex_y = a_val * vertex_x**2 + b_val * vertex_x + c_val

    # Compute domain
    if domain is None:
        if solutions_list:
            real_sols = [float(sp.re(s)) for s in solutions_list if abs(sp.im(s)) < 1e-10]
            if real_sols:
                margin = max(abs(max(real_sols) - vertex_x), abs(min(real_sols) - vertex_x)) + 3
                domain = (vertex_x - margin, vertex_x + margin)
            else:
                domain = (vertex_x - 5, vertex_x + 5)
        else:
            domain = (vertex_x - 5, vertex_x + 5)

    # Create plot
    fig, ax = plt.subplots(1, 1, figsize=(12, 8))

    from .core import to_numeric
    f = to_numeric(poly_expr, variable)
    x = np.linspace(domain[0], domain[1], 1000)
    y = f(x)

    # Plot parabola
    ax.plot(x, y, 'b-', linewidth=2.5, label=f'f({variable}) = {a}*{variable}² + {b}*{variable} + {c}')

    # Mark vertex
    ax.plot(vertex_x, vertex_y, 'mo', markersize=15, label=f'Vertex ({vertex_x:.3f}, {vertex_y:.3f})', zorder=5)

    # Axis of symmetry
    ax.axvline(x=vertex_x, color='magenta', linestyle='--', alpha=0.5,
              linewidth=2, label=f'Axis: {variable}={vertex_x:.3f}')

    # x-axis
    ax.axhline(y=0, color='k', linestyle='-', alpha=0.3, linewidth=1)

    # Mark roots
    real_roots = [float(sp.re(s)) for s in solutions_list if abs(sp.im(s)) < 1e-10]
    for i, root in enumerate(real_roots, 1):
        ax.plot(root, 0, 'ro', markersize=12, zorder=5)
        ax.annotate(f'Root {i}\n{variable}={root:.3f}',
                   xy=(root, 0),
                   xytext=(root, 0.1 * (max(y) - min(y))),
                   ha='center',
                   fontsize=10,
                   bbox=dict(boxstyle='round,pad=0.4', facecolor='yellow', alpha=0.8),
                   arrowprops=dict(arrowstyle='->', color='red', lw=1.5))

    # Add discriminant info
    discriminant = b_val**2 - 4*a_val*c_val
    disc_text = f"Discriminant: Δ = {discriminant:.4f}\n"
    if discriminant > 0:
        disc_text += "Two real roots"
    elif abs(discriminant) < 1e-10:
        disc_text += "One repeated root"
    else:
        disc_text += "Two complex roots"

    disc_text += f"\nVertex: ({vertex_x:.3f}, {vertex_y:.3f})"
    disc_text += f"\nOpens: {'upward' if a_val > 0 else 'downward'}"

    ax.text(0.02, 0.98, disc_text, transform=ax.transAxes,
            fontsize=10, verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.9))

    ax.grid(True, alpha=0.3)
    ax.set_xlabel(str(variable), fontsize=12)
    ax.set_ylabel(f'f({variable})', fontsize=12)
    ax.set_title('Quadratic Equation - Geometric Visualization', fontsize=14, fontweight='bold')
    ax.legend(fontsize=10, loc='upper right')

    plt.tight_layout()

    if show:
        plt.show()

    return fig, ax

