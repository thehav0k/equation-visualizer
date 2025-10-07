from __future__ import annotations

import streamlit as st
import io

try:
    from equation_visualizer.visualization import plot_expression, plot_expressions
    from equation_visualizer.data import sample_function
    from equation_visualizer.solvers import (
        solve_polynomial,
        solve_linear_system,
        solve_equation,
    )
    from equation_visualizer.solver_visualization import (
        visualize_polynomial_solution,
        visualize_linear_system_2d,
        visualize_linear_system_3d,
        visualize_quadratic_geometry,
    )
except ModuleNotFoundError:
    # Fallback: add project root to sys.path to allow local run without install
    import os, sys
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
    from equation_visualizer.visualization import plot_expression, plot_expressions
    from equation_visualizer.data import sample_function
    from equation_visualizer.solvers import (
        solve_polynomial,
        solve_linear_system,
        solve_equation,
    )
    from equation_visualizer.solver_visualization import (
        visualize_polynomial_solution,
        visualize_linear_system_2d,
        visualize_linear_system_3d,
        visualize_quadratic_geometry,
    )

st.set_page_config(page_title="Equation Visualizer", layout="wide")

st.title("Equation Visualizer")

# Cache data sampling to speed up table display and CSV downloads
@st.cache_data(show_spinner=False)
def _cached_sample(
    expr: str,
    var: str,
    domain: tuple[float, float],
    num_points: int,
    approx: str | None,
    approx_order: int,
    approx_around: float,
):
    return sample_function(
        expr,
        var=var,
        domain=domain,
        num_points=num_points,
        approx=approx,
        approx_order=approx_order,
        approx_around=approx_around,
    )

with st.sidebar:
    st.header("Controls")

    app_mode = st.radio(
        "Task",
        ["Plot Functions", "Solve Equations"],
        index=0,
        help="Choose whether to plot functions or solve equations",
    )

    if app_mode == "Plot Functions":
        # Mode selection
        mode = st.radio("Mode", ["Single Equation", "Multiple Equations"], index=0)

        # Common variable for plotting
        var_plot = st.text_input("Variable", value="x", help="Symbol used as the variable in expressions (e.g., x)")
        var_plot = (var_plot or "x").strip() or "x"

        if mode == "Single Equation":
            expr = st.text_input("f(x) =", value="exp(x)", key="single_expr")
            # Group approximation controls to reduce clutter
            with st.expander("Advanced: Approximation", expanded=False):
                approx = st.selectbox("Approximation", options=["none", "taylor"], index=0)
                order = st.slider("Order (Taylor)", min_value=0, max_value=30, value=5)
                around = st.slider("Around (Taylor)", min_value=-5.0, max_value=5.0, value=0.0, step=0.1)
                show_error = st.checkbox("Show approximation error", value=True)
        else:
            # Multi-equation mode
            if "equations" not in st.session_state:
                st.session_state.equations = ["sin(x)", "cos(x)"]

            st.subheader("Equations")

            # Optional reset
            col_reset, col_add = st.columns([1, 1])
            with col_reset:
                if st.button("Reset", key="plot_reset"):
                    st.session_state.equations = ["sin(x)", "cos(x)"]
                    st.rerun()
            with col_add:
                if st.button("➕ Add Equation", key="plot_add"):
                    st.session_state.equations.append("x^2")
                    st.rerun()

            # Display current equations with remove buttons
            equations_to_remove = []
            for i, eq in enumerate(st.session_state.equations):
                col1, col2 = st.columns([4, 1])
                with col1:
                    new_eq = st.text_input(f"Equation {i+1}", value=eq, key=f"plot_eq_{i}")
                    st.session_state.equations[i] = new_eq
                with col2:
                    if st.button("❌", key=f"plot_remove_{i}"):
                        equations_to_remove.append(i)

            # Remove equations marked for deletion
            for idx in reversed(equations_to_remove):
                st.session_state.equations.pop(idx)

        # Common controls
        a, b = st.slider("Domain", min_value=-20.0, max_value=20.0, value=(-3.0, 3.0), step=0.1)
        points = st.number_input("# points", min_value=101, max_value=5001, step=100, value=1001)

    else:
        # Solve Equations mode
        solve_mode = st.radio("Solve", ["Single equation", "Linear system"], index=0)
        if solve_mode == "Single equation":
            eq_text = st.text_input("Equation", value="x^2 - 5*x + 6 = 0", help="Example: x^2 - 5*x + 6 = 0")
            var_text = st.text_input("Variable (optional)", value="x")
            geometry = st.checkbox("Quadratic geometry (vertex, axis)", value=True)
            dom_solve = st.slider("Plot domain", min_value=-20.0, max_value=20.0, value=(-6.0, 6.0), step=0.5)
        else:
            if "solver_eqs" not in st.session_state:
                st.session_state.solver_eqs = ["2*x + y = 5", "x - y = 1"]
            st.subheader("System equations")

            col_reset_sys, col_add_sys = st.columns([1, 1])
            with col_reset_sys:
                if st.button("Reset", key="sys_reset"):
                    st.session_state.solver_eqs = ["2*x + y = 5", "x - y = 1"]
                    st.rerun()
            with col_add_sys:
                if st.button("➕ Add Equation", key="sys_add"):
                    st.session_state.solver_eqs.append("x + y = 0")
                    st.rerun()

            sys_to_remove = []
            for i, eq in enumerate(st.session_state.solver_eqs):
                col1, col2 = st.columns([4, 1])
                with col1:
                    new_eq = st.text_input(f"Eq {i+1}", value=eq, key=f"sys_eq_{i}")
                    st.session_state.solver_eqs[i] = new_eq
                with col2:
                    if st.button("❌", key=f"sys_remove_{i}"):
                        sys_to_remove.append(i)
            for idx in reversed(sys_to_remove):
                st.session_state.solver_eqs.pop(idx)
            dom2 = st.slider("Visualization domain", min_value=-20.0, max_value=20.0, value=(-5.0, 5.0), step=0.5)

left, right = st.columns([3, 2])

with left:
    st.subheader("Output")

    if app_mode == "Plot Functions":
        if mode == "Single Equation":
            try:
                with st.spinner("Plotting…"):
                    fig, ax = plot_expression(
                        expr,
                        var=var_plot,
                        domain=(a, b),
                        num_points=int(points),
                        approx=None if approx == "none" else approx,
                        approx_order=int(order),
                        approx_around=float(around),
                        show_error=bool(show_error),
                        show=False,
                    )
                st.pyplot(fig)
                # Download figure as PNG
                buf = io.BytesIO()
                fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
                st.download_button(
                    "Download plot (PNG)", data=buf.getvalue(), file_name="plot_single.png", mime="image/png"
                )
            except Exception as e:
                st.error(f"Failed to plot expression: {e}")
        else:
            if st.session_state.equations:
                try:
                    with st.spinner("Plotting multiple expressions…"):
                        fig, ax = plot_expressions(
                            st.session_state.equations,
                            var=var_plot,
                            domain=(a, b),
                            num_points=int(points),
                            show=False,
                            title="Multiple Equations",
                        )
                    st.pyplot(fig)
                    buf = io.BytesIO()
                    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
                    st.download_button(
                        "Download plot (PNG)", data=buf.getvalue(), file_name="plot_multiple.png", mime="image/png"
                    )
                except Exception as e:
                    st.error(f"Failed to plot expressions: {e}")
            else:
                st.warning("Add at least one equation to plot")
    else:
        # Solve Equations
        if solve_mode == "Single equation":
            if eq_text.strip():
                try:
                    with st.spinner("Solving…"):
                        # Solve (auto-detect polynomial and degree)
                        solution = solve_polynomial(eq_text, variable=var_text.strip() or None)
                        # Choose visualization
                        fig, ax = None, None
                        if "Quadratic" in solution.equation_type and geometry:
                            fig, ax = visualize_quadratic_geometry(solution, domain=(dom_solve[0], dom_solve[1]), show=False)
                        else:
                            fig, ax = visualize_polynomial_solution(solution, domain=(dom_solve[0], dom_solve[1]), show=False)
                    if fig is not None:
                        st.pyplot(fig)
                        buf = io.BytesIO()
                        fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
                        st.download_button(
                            "Download plot (PNG)", data=buf.getvalue(), file_name="solve_single.png", mime="image/png"
                        )
                except Exception as e:
                    st.error(f"Failed to solve/visualize: {e}")
            else:
                st.info("Enter an equation to solve.")
        else:
            # Linear system
            if st.session_state.solver_eqs:
                try:
                    with st.spinner("Solving system…"):
                        sol = solve_linear_system(st.session_state.solver_eqs)
                        # Decide visualization by variable count
                        nvars = len(sol.solutions)
                        if nvars == 2:
                            fig, ax = visualize_linear_system_2d(sol, st.session_state.solver_eqs, domain=(dom2[0], dom2[1]), show=False)
                            st.pyplot(fig)
                            buf = io.BytesIO()
                            fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
                            st.download_button(
                                "Download plot (PNG)", data=buf.getvalue(), file_name="solve_system_2d.png", mime="image/png"
                            )
                        elif nvars == 3:
                            fig, ax = visualize_linear_system_3d(sol, st.session_state.solver_eqs, domain=(dom2[0], dom2[1]), show=False)
                            st.pyplot(fig)
                            buf = io.BytesIO()
                            fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
                            st.download_button(
                                "Download plot (PNG)", data=buf.getvalue(), file_name="solve_system_3d.png", mime="image/png"
                            )
                        else:
                            st.info("Visualization is available for 2 or 3 variables. Showing steps and solutions on the right.")
                except Exception as e:
                    st.error(f"Failed to solve/visualize system: {e}")
            else:
                st.info("Add at least two equations to form a system.")

with right:
    st.subheader("Details")

    if app_mode == "Plot Functions":
        if mode == "Single Equation":
            try:
                df = _cached_sample(
                    expr,
                    var_plot,
                    domain=(a, b),
                    num_points=int(points),
                    approx=None if approx == "none" else approx,
                    approx_order=int(order),
                    approx_around=float(around),
                )
                st.dataframe(df.head(20))
                csv = df.to_csv(index=False).encode("utf-8")
                st.download_button("Download data (CSV)", data=csv, file_name="sample_single.csv", mime="text/csv")
            except Exception as e:
                st.error(f"Failed to generate data: {e}")
        else:
            st.write(f"**Number of equations:** {len(st.session_state.equations)}")
            for i, eq in enumerate(st.session_state.equations):
                st.code(f"{i+1}. {eq}")
    else:
        if solve_mode == "Single equation":
            if 'solution' in locals():
                with st.expander("Step-by-step solution", expanded=True):
                    for i, step in enumerate(solution.steps, 1):
                        st.markdown(f"{i}. {step.description}")
                        if step.equation is not None:
                            st.code(str(step.equation))
                        if step.expression is not None:
                            st.code(str(step.expression))
                st.markdown("**Solutions:**")
                try:
                    # Display solutions dict-friendly
                    out = {str(k): v if isinstance(v, list) else [v] for k, v in solution.solutions.items()}
                    st.json({"solutions": {k: [str(x) for x in vs] for k, vs in out.items()}})
                except Exception:
                    st.write(solution.solutions)
        else:
            if 'sol' in locals():
                with st.expander("Step-by-step solution", expanded=True):
                    for i, step in enumerate(sol.steps, 1):
                        st.markdown(f"{i}. {step.description}")
                        if step.equation is not None:
                            st.code(str(step.equation))
                        if step.expression is not None:
                            st.code(str(step.expression))
                st.markdown("**Solutions:**")
                try:
                    out = {str(k): str(v) for k, v in sol.solutions.items()}
                    st.json({"solutions": out, "type": sol.equation_type})
                except Exception:
                    st.write(sol.solutions)

st.caption("Tip: Use '^' for powers (e.g., x^2). The app will interpret it correctly.")
