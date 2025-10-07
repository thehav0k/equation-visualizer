from .core import (
    parse_expression,
    simplify_expr,
    expand_expr,
    differentiate_expr,
    solve_real_roots,
    to_numeric,
    DEFAULT_SYMBOLS,
)
from .approximations import taylor_polynomial
from .visualization import plot_expression, plot_expressions, interactive_notebook
from .data import sample_function, dataframe_to_csv
from .solvers import (
    solve_equation,
    solve_linear_system,
    solve_polynomial,
    Solution,
    SolutionStep,
)
from .solver_visualization import (
    visualize_polynomial_solution,
    visualize_linear_system_2d,
    visualize_linear_system_3d,
    visualize_quadratic_geometry,
)

__all__ = [
    "parse_expression",
    "simplify_expr",
    "expand_expr",
    "differentiate_expr",
    "solve_real_roots",
    "to_numeric",
    "DEFAULT_SYMBOLS",
    "taylor_polynomial",
    "plot_expression",
    "plot_expressions",
    "interactive_notebook",
    "sample_function",
    "dataframe_to_csv",
    "solve_equation",
    "solve_linear_system",
    "solve_polynomial",
    "Solution",
    "SolutionStep",
    "visualize_polynomial_solution",
    "visualize_linear_system_2d",
    "visualize_linear_system_3d",
    "visualize_quadratic_geometry",
]

__version__ = "0.1.0"
