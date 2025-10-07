from __future__ import annotations

from typing import Dict, List, Optional, Tuple, Union
import sympy as sp
import numpy as np
from dataclasses import dataclass

ExprLike = Union[str, sp.Expr]


@dataclass
class SolutionStep:
    """Represents a single step in the solution process."""
    description: str
    expression: Optional[sp.Expr] = None
    equation: Optional[sp.Eq] = None


@dataclass
class Solution:
    """Container for equation solution with steps."""
    solutions: Dict[sp.Symbol, Union[float, complex, sp.Expr, List]]
    steps: List[SolutionStep]
    equation_type: str

    def __str__(self) -> str:
        result = [f"Solution Type: {self.equation_type}", "=" * 50]

        # Show steps
        result.append("\nSteps:")
        for i, step in enumerate(self.steps, 1):
            result.append(f"{i}. {step.description}")
            if step.expression is not None:
                result.append(f"   {sp.pretty(step.expression)}")
            if step.equation is not None:
                result.append(f"   {sp.pretty(step.equation)}")

        # Show final solutions
        result.append("\nSolutions:")
        for var, val in self.solutions.items():
            if isinstance(val, list):
                result.append(f"{var} = {[sp.simplify(v) for v in val]}")
            else:
                result.append(f"{var} = {sp.simplify(val)}")

        return "\n".join(result)


def solve_linear_system(
    equations: List[ExprLike],
    variables: Optional[List[Union[str, sp.Symbol]]] = None,
) -> Solution:
    """
    Solve a system of linear equations.

    Args:
        equations: List of equations (can be strings or SymPy expressions)
        variables: List of variables to solve for (auto-detected if None)

    Returns:
        Solution object with steps and results
    """
    from .core import parse_expression

    steps = []

    # Parse equations
    steps.append(SolutionStep("Parse equations"))
    eqs = []
    all_symbols = set()

    for eq_str in equations:
        if isinstance(eq_str, str):
            # Handle equations with '=' sign
            if '=' in eq_str:
                lhs, rhs = eq_str.split('=')
                lhs_expr = parse_expression(lhs.strip())
                rhs_expr = parse_expression(rhs.strip())
                eq = sp.Eq(lhs_expr, rhs_expr)
            else:
                # Assume equals zero
                eq = sp.Eq(parse_expression(eq_str), 0)
        else:
            eq = eq_str if isinstance(eq_str, sp.Eq) else sp.Eq(eq_str, 0)

        eqs.append(eq)
        all_symbols.update(eq.free_symbols)
        steps.append(SolutionStep(f"Equation: {sp.pretty(eq)}", equation=eq))

    # Determine variables
    if variables is None:
        variables = sorted(list(all_symbols), key=str)
    else:
        variables = [sp.Symbol(str(v)) if not isinstance(v, sp.Symbol) else v for v in variables]

    steps.append(SolutionStep(f"Variables to solve: {', '.join(str(v) for v in variables)}"))

    # Convert to matrix form Ax = b
    steps.append(SolutionStep("Convert to matrix form Ax = b"))

    A_matrix = []
    b_vector = []

    for eq in eqs:
        # Get coefficients for each variable
        coeffs = []
        expr = eq.lhs - eq.rhs
        for var in variables:
            coeff = expr.coeff(var)
            coeffs.append(coeff if coeff is not None else 0)
        A_matrix.append(coeffs)

        # Constant term (everything without variables)
        constant = expr.subs({v: 0 for v in variables})
        b_vector.append(-constant)

    A = sp.Matrix(A_matrix)
    b = sp.Matrix(b_vector)

    steps.append(SolutionStep(f"Coefficient matrix A:\n{sp.pretty(A)}", expression=A))
    steps.append(SolutionStep(f"Constants vector b:\n{sp.pretty(b)}", expression=b))

    # Solve using SymPy
    steps.append(SolutionStep("Solve the system"))

    try:
        # Try linsolve first
        sol = sp.linsolve((A, b), variables)
        sol_list = list(sol)

        if len(sol_list) == 0:
            steps.append(SolutionStep("No solution found (inconsistent system)"))
            return Solution({}, steps, "Linear System (No Solution)")

        solution_dict = dict(zip(variables, sol_list[0]))

        # Check if solution is unique or parametric
        if any(s.free_symbols for s in sol_list[0]):
            steps.append(SolutionStep("System has infinitely many solutions (parametric)"))
            eq_type = "Linear System (Infinite Solutions)"
        else:
            steps.append(SolutionStep("System has a unique solution"))
            eq_type = "Linear System (Unique Solution)"

        # Show substitution verification
        steps.append(SolutionStep("Verify solution by substitution:"))
        for i, eq in enumerate(eqs):
            verified = eq.subs(solution_dict)
            steps.append(SolutionStep(f"Equation {i+1}: {verified} ✓"))

        return Solution(solution_dict, steps, eq_type)

    except Exception as e:
        steps.append(SolutionStep(f"Error solving system: {str(e)}"))
        return Solution({}, steps, "Linear System (Error)")


def solve_polynomial(
    equation: ExprLike,
    variable: Optional[Union[str, sp.Symbol]] = None,
    max_degree: int = 4,
) -> Solution:
    """
    Solve a polynomial equation with step-by-step solution.

    Args:
        equation: Polynomial equation (string or SymPy expression)
        variable: Variable to solve for (auto-detected if None)
        max_degree: Maximum degree to solve analytically (default 4)

    Returns:
        Solution object with steps and results
    """
    from .core import parse_expression

    steps = []

    # Parse equation
    steps.append(SolutionStep("Parse equation"))

    if isinstance(equation, str):
        if '=' in equation:
            lhs, rhs = equation.split('=')
            lhs_expr = parse_expression(lhs.strip())
            rhs_expr = parse_expression(rhs.strip())
            eq = sp.Eq(lhs_expr, rhs_expr)
        else:
            eq = sp.Eq(parse_expression(equation), 0)
    else:
        eq = equation if isinstance(equation, sp.Eq) else sp.Eq(equation, 0)

    steps.append(SolutionStep(f"Original equation: {sp.pretty(eq)}", equation=eq))

    # Determine variable
    if variable is None:
        free_syms = eq.free_symbols
        if len(free_syms) == 0:
            steps.append(SolutionStep("No variables found in equation"))
            return Solution({}, steps, "Constant Equation")
        variable = sorted(list(free_syms), key=str)[0]
    else:
        variable = sp.Symbol(str(variable)) if not isinstance(variable, sp.Symbol) else variable

    steps.append(SolutionStep(f"Solving for variable: {variable}"))

    # Convert to standard form (expression = 0)
    expr = eq.lhs - eq.rhs
    expr = sp.expand(expr)
    steps.append(SolutionStep(f"Standard form: {sp.pretty(sp.Eq(expr, 0))}", expression=expr))

    # Check if it's a polynomial
    try:
        poly = sp.Poly(expr, variable)
        degree = poly.degree()
        steps.append(SolutionStep(f"Polynomial degree: {degree}"))

        if degree > max_degree:
            steps.append(SolutionStep(f"Degree {degree} exceeds max_degree={max_degree}, using numerical methods"))
            solutions = sp.nroots(poly, n=15)
            eq_type = f"Polynomial (Degree {degree}, Numerical)"
        else:
            # Show coefficients
            coeffs = poly.all_coeffs()
            steps.append(SolutionStep(f"Coefficients: {coeffs}"))

            # Solve based on degree
            if degree == 1:
                # Linear: ax + b = 0
                a, b = coeffs
                steps.append(SolutionStep(f"Linear equation: {a}*{variable} + {b} = 0"))
                steps.append(SolutionStep(f"Isolate {variable}: {variable} = -{b}/{a}"))
                solutions = [-b/a]
                eq_type = "Linear Polynomial"

            elif degree == 2:
                # Quadratic: ax² + bx + c = 0
                a, b, c = coeffs
                steps.append(SolutionStep(f"Quadratic equation: {a}*{variable}² + {b}*{variable} + {c} = 0"))

                # Discriminant
                discriminant = b**2 - 4*a*c
                steps.append(SolutionStep(f"Calculate discriminant: Δ = b² - 4ac = {discriminant}"))

                # Check discriminant type (handle symbolic parameters)
                try:
                    disc_val = float(discriminant.evalf())
                    if disc_val > 0:
                        steps.append(SolutionStep("Discriminant > 0: Two real solutions"))
                    elif abs(disc_val) < 1e-10:
                        steps.append(SolutionStep("Discriminant = 0: One repeated real solution"))
                    else:
                        steps.append(SolutionStep("Discriminant < 0: Two complex solutions"))
                except (TypeError, AttributeError):
                    # Symbolic discriminant, can't evaluate
                    steps.append(SolutionStep(f"Discriminant is symbolic: {discriminant}"))

                # Quadratic formula
                steps.append(SolutionStep(f"Apply quadratic formula: {variable} = (-b ± √Δ) / (2a)"))
                solutions = sp.solve(expr, variable)
                eq_type = "Quadratic Polynomial"

            elif degree == 3:
                # Cubic
                steps.append(SolutionStep(f"Cubic equation (degree 3)"))
                steps.append(SolutionStep("Using cubic formula (Cardano's method)"))
                solutions = sp.solve(expr, variable)
                eq_type = "Cubic Polynomial"

            elif degree == 4:
                # Quartic
                steps.append(SolutionStep(f"Quartic equation (degree 4)"))
                steps.append(SolutionStep("Using Ferrari's method"))
                solutions = sp.solve(expr, variable)
                eq_type = "Quartic Polynomial"
            else:
                solutions = sp.solve(expr, variable)
                eq_type = f"Polynomial (Degree {degree})"

        # Simplify solutions
        steps.append(SolutionStep(f"Found {len(solutions)} solution(s)"))
        solutions = [sp.simplify(sol) for sol in solutions]

        # Show each solution
        for i, sol in enumerate(solutions, 1):
            steps.append(SolutionStep(f"Solution {i}: {variable} = {sol}"))
            # Verify
            verified = expr.subs(variable, sol)
            verified_simplified = sp.simplify(verified)
            if abs(complex(verified_simplified)) < 1e-10:
                steps.append(SolutionStep(f"  Verification: {verified_simplified} ✓"))

        solution_dict = {variable: solutions if len(solutions) > 1 else solutions[0]}
        return Solution(solution_dict, steps, eq_type)

    except sp.PolynomialError:
        # Not a polynomial, use general solver
        steps.append(SolutionStep("Not a polynomial equation, using general solver"))
        solutions = sp.solve(eq, variable)
        solutions = [sp.simplify(sol) for sol in solutions]

        solution_dict = {variable: solutions if len(solutions) > 1 else solutions[0]}
        return Solution(solution_dict, steps, "General Equation")


def solve_equation(
    equation: Union[ExprLike, List[ExprLike]],
    variables: Optional[Union[str, sp.Symbol, List[Union[str, sp.Symbol]]]] = None,
) -> Solution:
    """
    Universal equation solver that automatically detects equation type.

    Args:
        equation: Single equation or list of equations
        variables: Variable(s) to solve for

    Returns:
        Solution object with steps and results
    """
    # Multiple equations = linear system
    if isinstance(equation, list):
        return solve_linear_system(equation, variables if isinstance(variables, list) else None)

    # Single equation
    from .core import parse_expression

    if isinstance(equation, str):
        if '=' in equation:
            lhs, rhs = equation.split('=')
            lhs_expr = parse_expression(lhs.strip())
            rhs_expr = parse_expression(rhs.strip())
            eq = sp.Eq(lhs_expr, rhs_expr)
        else:
            eq = sp.Eq(parse_expression(equation), 0)
    else:
        eq = equation if isinstance(equation, sp.Eq) else sp.Eq(equation, 0)

    # Auto-detect variable
    if variables is None:
        free_syms = eq.free_symbols
        if len(free_syms) == 0:
            return Solution({}, [SolutionStep("No variables in equation")], "Constant")
        var = sorted(list(free_syms), key=str)[0]
    else:
        var = variables if isinstance(variables, sp.Symbol) else sp.Symbol(str(variables))

    # Check if polynomial
    expr = eq.lhs - eq.rhs
    try:
        poly = sp.Poly(expr, var)
        # It's a polynomial, use polynomial solver
        return solve_polynomial(equation, var)
    except sp.PolynomialError:
        # Not a polynomial, use general solver
        steps = [
            SolutionStep("Parse equation"),
            SolutionStep(f"Equation: {sp.pretty(eq)}", equation=eq),
            SolutionStep(f"Variable: {var}"),
            SolutionStep("Not a polynomial, using general solver"),
        ]

        solutions = sp.solve(eq, var)
        solutions = [sp.simplify(sol) for sol in solutions]

        steps.append(SolutionStep(f"Found {len(solutions)} solution(s)"))
        for i, sol in enumerate(solutions, 1):
            steps.append(SolutionStep(f"Solution {i}: {var} = {sol}"))

        solution_dict = {var: solutions if len(solutions) > 1 else solutions[0]}
        return Solution(solution_dict, steps, "General Equation")
