# Equation Visualizer

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A comprehensive Python toolkit for visualizing and solving mathematical equations with step-by-step solutions. Built with SymPy, NumPy, Matplotlib, and Streamlit.

---

## 📋 Table of Contents

- [Features](#-features)
- [Quick Start](#-quick-start)
- [Installation](#-installation)
- [Usage](#-usage)
  - [Web Interface](#web-interface-recommended)
  - [Command Line Interface](#command-line-interface)
  - [Python API](#python-api)
- [Examples](#-examples)
- [API Reference](#-api-reference)
- [Equation Solvers](#-equation-solvers)
- [Visualization Options](#-visualization-options)
- [Contributing](#-contributing)
- [Troubleshooting](#-troubleshooting)
- [License](#-license)

---

## ✨ Features

- 🎯 **Equation Solver**: Solve polynomial equations (linear, quadratic, cubic, quartic) and linear systems with detailed step-by-step solutions
- 📊 **Rich Visualizations**: 2D/3D plots, root visualization, geometric analysis for quadratics
- 📈 **Function Plotting**: Plot single or multiple functions with Taylor approximation and error analysis
- 🌐 **Web Interface**: Interactive Streamlit app with intuitive controls
- 💻 **CLI Tools**: Command-line interface for automation and scripting
- 🐍 **Python API**: Full programmatic access for integration
- 📥 **Export Options**: Download plots as PNG and data as CSV

---

## 🚀 Quick Start

**The easiest way to get started (one command):**

```bash
./RUN_STREAMLIT.sh
```

This single command will:
- ✅ Check Python installation (Python 3.10+)
- ✅ Create virtual environment automatically
- ✅ Install all dependencies
- ✅ Launch the web interface

The app opens at `http://localhost:8501` with a full interactive GUI.

**First time users:** Try plotting `sin(x)` or solving `x^2 - 5*x + 6 = 0` to see it in action!

---

## 📦 Installation

### Option 1: One-Click Setup (Recommended)

```bash
git clone https://github.com/yourusername/equation-visualizer.git
cd equation-visualizer
./RUN_STREAMLIT.sh
```

### Option 2: Manual Installation

```bash
# Clone repository
git clone https://github.com/yourusername/equation-visualizer.git
cd equation-visualizer

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install package
pip install -e .
```

### Option 3: Developer Installation

```bash
# Install with development tools (pytest, black, flake8, mypy)
pip install -e ".[dev]"
```

### Requirements

- **Python**: 3.10 or higher
- **Core Dependencies** (auto-installed):
  - sympy >= 1.12
  - numpy >= 1.25
  - matplotlib >= 3.8
  - pandas >= 2.0
  - streamlit >= 1.30

---

## 📖 Usage

### Web Interface (Recommended)

Launch the interactive web application:

```bash
streamlit run equation_visualizer/streamlit_app.py
```

Or use the one-click launcher:

```bash
./RUN_STREAMLIT.sh
```

#### Web Interface Features:

**Plot Functions Mode:**
- Single equation plotting with Taylor approximation
- Multiple equations comparison
- Adjustable domain, points, and variable
- Advanced controls (approximation order, expansion point)
- Download plots as PNG
- Export data as CSV

**Solve Equations Mode:**
- Polynomial solver (linear, quadratic, cubic, quartic)
- Linear system solver (2D and 3D visualization)
- Step-by-step solution display
- Geometric analysis for quadratics (vertex, axis of symmetry)
- Download solution plots

---

### Command Line Interface

#### Solve Equations

**Quadratic Equation:**
```bash
python -m equation_visualizer.solver_cli \
  --equation "x^2 - 5*x + 6 = 0" \
  --geometry \
  --save output.png
```

**Linear System (2D):**
```bash
python -m equation_visualizer.solver_cli \
  --system "2*x + y = 5" "x - y = 1" \
  --save system2d.png
```

**Linear System (3D):**
```bash
python -m equation_visualizer.solver_cli \
  --system "x + y + z = 6" "2*x - y + z = 3" "x + 2*y - z = 2" \
  --save system3d.png
```

**Cubic Equation:**
```bash
python -m equation_visualizer.solver_cli \
  --equation "x^3 - 6*x^2 + 11*x - 6 = 0" \
  --polynomial \
  --save cubic.png
```

**Show Steps Only (No Plot):**
```bash
python -m equation_visualizer.solver_cli \
  --equation "x^2 - 3*x + 2 = 0" \
  --steps-only
```

#### Plot Functions

**Single Function with Taylor Approximation:**
```bash
python -m equation_visualizer.cli \
  --expr "exp(x)" \
  --domain -2,2 \
  --approx taylor \
  --order 5 \
  --error \
  --save exp_taylor.png
```

**Multiple Functions:**
```bash
python -m equation_visualizer.cli \
  --expr "sin(x)" --label "Sine" \
  --expr "cos(x)" --label "Cosine" \
  --expr "tan(x)" --label "Tangent" \
  --domain -3.14,3.14 \
  --title "Trigonometric Functions" \
  --save trig.png
```

**Save Data to CSV:**
```bash
python -m equation_visualizer.cli \
  --expr "x^2" \
  --domain -5,5 \
  --points 1000 \
  --csv data.csv
```

---

### Python API

#### Basic Usage

```python
from equation_visualizer import (
    solve_polynomial,
    solve_linear_system,
    visualize_quadratic_geometry,
    plot_expressions
)

# Solve quadratic equation
solution = solve_polynomial("x^2 - 5*x + 6 = 0")
print(solution)  # Shows step-by-step solution

# Visualize with geometry
visualize_quadratic_geometry(solution)
```

#### Solve Linear Systems

```python
from equation_visualizer import solve_linear_system, visualize_linear_system_2d

# 2x2 system
equations = ["2*x + y = 5", "x - y = 1"]
solution = solve_linear_system(equations)
print(solution)

# Visualize
visualize_linear_system_2d(solution, equations)
```

#### Plot Multiple Functions

```python
from equation_visualizer import plot_expressions

# Compare functions
plot_expressions(
    ["sin(x)", "cos(x)", "x^2"],
    domain=(-3, 3),
    labels=["Sine", "Cosine", "Quadratic"],
    colors=["red", "blue", "green"],
    title="Function Comparison"
)
```

#### Taylor Approximation

```python
from equation_visualizer import plot_expression, taylor_polynomial

# Plot function with Taylor approximation
plot_expression(
    "exp(x)",
    domain=(-2, 2),
    approx="taylor",
    approx_order=5,
    approx_around=0,
    show_error=True
)

# Get Taylor polynomial as expression
poly = taylor_polynomial("sin(x)", order=7, around=0)
print(poly)
```

---

## 🎓 Examples

### Example 1: Solve and Visualize Quadratic

```python
from equation_visualizer import solve_polynomial, visualize_quadratic_geometry

# Solve x² - 4x + 3 = 0
solution = solve_polynomial("x^2 - 4*x + 3 = 0")

# Print step-by-step solution
print(solution)

# Output:
# 1. Parse equation
# 2. Standard form: x² - 4x + 3 = 0
# 3. Calculate discriminant: Δ = 4
# 4. Discriminant > 0: Two real solutions
# 5. Apply quadratic formula: x = (4 ± 2) / 2
# 6. Solution 1: x = 3
# 7. Solution 2: x = 1

# Visualize with vertex and roots marked
visualize_quadratic_geometry(solution)
```

### Example 2: Compare Polynomial Family

```python
from equation_visualizer import plot_expressions

# Compare x, x², x³, x⁴
plot_expressions(
    ["x", "x^2", "x^3", "x^4"],
    domain=(-2, 2),
    labels=["Linear", "Quadratic", "Cubic", "Quartic"],
    colors=["blue", "green", "red", "purple"],
    linestyles=["-", "--", "-.", ":"],
    title="Polynomial Family"
)
```

### Example 3: Solve 3D Linear System

```python
from equation_visualizer import solve_linear_system, visualize_linear_system_3d

equations = [
    "x + y + z = 6",
    "2*x - y + z = 3",
    "x + 2*y - z = 2"
]

solution = solve_linear_system(equations)
print(f"Solution: x={solution.solutions['x']}, "
      f"y={solution.solutions['y']}, "
      f"z={solution.solutions['z']}")

# Visualize as intersecting planes
visualize_linear_system_3d(solution, equations)
```

### Example 4: Error Analysis

```python
from equation_visualizer import sample_function
import matplotlib.pyplot as plt

# Sample exp(x) with Taylor approximation
df = sample_function(
    "exp(x)",
    domain=(-3, 3),
    num_points=500,
    approx="taylor",
    approx_order=5,
    approx_around=0
)

# Plot error
plt.figure(figsize=(10, 4))
plt.subplot(1, 2, 1)
plt.plot(df['x'], df['y_exact'], label='Exact')
plt.plot(df['x'], df['y_approx'], '--', label='Taylor (order 5)')
plt.legend()
plt.grid(True)

plt.subplot(1, 2, 2)
plt.plot(df['x'], df['error'], 'r', label='Absolute Error')
plt.legend()
plt.grid(True)
plt.show()
```

---

## 📚 API Reference

### Core Functions

#### `parse_expression(expr, symbols=None)`
Parse a string expression into a SymPy expression.

**Parameters:**
- `expr` (str | SymPy.Expr): Expression to parse
- `symbols` (dict, optional): Custom symbol mapping

**Returns:** SymPy.Expr

**Example:**
```python
from equation_visualizer import parse_expression
expr = parse_expression("x^2 + sin(x)")
```

#### `to_numeric(expr, vars='x', modules=None)`
Convert symbolic expression to numeric function.

**Parameters:**
- `expr` (str | SymPy.Expr): Expression
- `vars` (str | Symbol | list): Variable(s)
- `modules` (list, optional): Numeric modules (default: ['numpy'])

**Returns:** Callable function

**Example:**
```python
from equation_visualizer import to_numeric
import numpy as np

f = to_numeric("sin(x) + x^2", "x")
x = np.linspace(-3, 3, 100)
y = f(x)
```

### Solver Functions

#### `solve_polynomial(equation, variable=None, max_degree=4)`
Solve polynomial equations with step-by-step solutions.

**Parameters:**
- `equation` (str): Equation to solve
- `variable` (str, optional): Variable to solve for
- `max_degree` (int): Maximum degree for analytical solution

**Returns:** Solution object with `.solutions`, `.steps`, `.equation_type`

#### `solve_linear_system(equations, variables=None)`
Solve systems of linear equations.

**Parameters:**
- `equations` (list[str]): List of equations
- `variables` (list[str], optional): Variables to solve for

**Returns:** Solution object

#### `solve_equation(equation, variables=None)`
Universal solver (auto-detects equation type).

**Parameters:**
- `equation` (str | list[str]): Single equation or system
- `variables` (str | list[str], optional): Variable(s)

**Returns:** Solution object

### Visualization Functions

#### `plot_expression(expr, var='x', domain=(-5, 5), ...)`
Plot a single expression with optional approximation.

**Parameters:**
- `expr` (str): Expression to plot
- `var` (str): Variable name
- `domain` (tuple): (min, max) range
- `num_points` (int): Number of points
- `approx` (str, optional): 'taylor' or None
- `approx_order` (int): Taylor series order
- `approx_around` (float): Expansion point
- `show_error` (bool): Show approximation error
- `show` (bool): Display plot immediately

**Returns:** (fig, ax) tuple

#### `plot_expressions(expressions, var='x', domain=(-5, 5), ...)`
Plot multiple expressions on the same axes.

**Parameters:**
- `expressions` (list[str]): List of expressions
- `var` (str): Variable name
- `domain` (tuple): (min, max) range
- `labels` (list[str], optional): Custom labels
- `colors` (list[str], optional): Line colors
- `linestyles` (list[str], optional): Line styles
- `title` (str, optional): Plot title

**Returns:** (fig, ax) tuple

### Data Functions

#### `sample_function(expr, var='x', domain=(-5, 5), num_points=201, ...)`
Sample function values over a domain.

**Parameters:**
- `expr` (str): Expression
- `var` (str): Variable name
- `domain` (tuple): (min, max) range
- `num_points` (int): Number of points
- `approx` (str, optional): Approximation type
- `approx_order` (int): Order
- `approx_around` (float): Expansion point

**Returns:** pandas DataFrame with columns: x, y_exact, [y_approx, error]

---

## 🔧 Equation Solvers

### Supported Equation Types

#### 1. Linear Equations (Degree 1)
**Form:** `ax + b = 0`

**Example:**
```python
solution = solve_polynomial("2*x + 6 = 0")
# Solution: x = -3
```

#### 2. Quadratic Equations (Degree 2)
**Form:** `ax² + bx + c = 0`

**Method:** Quadratic formula with discriminant analysis

**Example:**
```python
solution = solve_polynomial("x^2 - 5*x + 6 = 0")
# Solutions: x = 2, x = 3
# Discriminant: Δ = 1 (two real roots)
```

#### 3. Cubic Equations (Degree 3)
**Form:** `ax³ + bx² + cx + d = 0`

**Method:** Cardano's formula

**Example:**
```python
solution = solve_polynomial("x^3 - 6*x^2 + 11*x - 6 = 0")
# Solutions: x = 1, x = 2, x = 3
```

#### 4. Quartic Equations (Degree 4)
**Form:** `ax⁴ + bx³ + cx² + dx + e = 0`

**Method:** Ferrari's method

**Example:**
```python
solution = solve_polynomial("x^4 - 5*x^2 + 4 = 0")
# Solutions: x = -2, x = -1, x = 1, x = 2
```

#### 5. Linear Systems
**Form:** System of n equations in n variables

**Method:** Matrix methods (Gaussian elimination)

**Example (2×2):**
```python
equations = ["2*x + y = 5", "x - y = 1"]
solution = solve_linear_system(equations)
# Solution: x = 2, y = 1
```

**Example (3×3):**
```python
equations = [
    "x + y + z = 6",
    "2*x - y + z = 3",
    "x + 2*y - z = 2"
]
solution = solve_linear_system(equations)
# Solution: x = 1, y = 2, z = 3
```

---

## 🎨 Visualization Options

### Available Plot Types

1. **Polynomial Solution Plot** - Curve with roots marked
2. **Quadratic Geometry Plot** - Parabola with vertex, axis, and roots
3. **Linear System 2D** - Intersecting lines with solution point
4. **Linear System 3D** - Intersecting planes
5. **Multi-Function Plot** - Multiple curves on same axes
6. **Error Analysis Plot** - Approximation error visualization

### Customization Options

```python
# Custom colors and styles
plot_expressions(
    ["sin(x)", "cos(x)"],
    colors=["#FF6B6B", "#4ECDC4"],
    linestyles=["-", "--"],
    title="Custom Styled Plot"
)

# Custom domain and resolution
plot_expression(
    "tan(x)",
    domain=(-1.5, 1.5),
    num_points=2000  # High resolution
)

# Save with custom DPI
fig, ax = plot_expression("x^2", show=False)
fig.savefig("output.png", dpi=300, bbox_inches="tight")
```

---

## 🤝 Contributing

Contributions are welcome! Here's how to contribute:

### Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork:**
   ```bash
   git clone https://github.com/yourusername/equation-visualizer.git
   cd equation-visualizer
   ```
3. **Set up development environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -e ".[dev]"
   ```

### Making Changes

1. **Create a feature branch:**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes** following the code style guidelines

3. **Test your changes:**
   ```bash
   # Test the Streamlit app
   streamlit run equation_visualizer/streamlit_app.py
   
   # Test CLI
   python -m equation_visualizer.cli --help
   python -m equation_visualizer.solver_cli --help
   ```

4. **Commit and push:**
   ```bash
   git commit -m "Add: description of changes"
   git push origin feature/your-feature-name
   ```

5. **Create a Pull Request** on GitHub

### Code Style Guidelines

- Follow PEP 8 conventions
- Use type hints where appropriate
- Add docstrings to functions and classes
- Keep functions focused and concise
- Use meaningful variable names

### Areas for Contribution

**High Priority:**
- Additional equation solvers (differential equations, inequalities)
- Performance optimizations
- Documentation improvements
- Bug fixes

**Medium Priority:**
- UI/UX enhancements
- Additional visualization types
- Export formats (LaTeX, PDF)

**Good First Issues:**
- Documentation typos
- Error message improvements
- Code formatting

---

## 🐛 Troubleshooting

### Common Issues

#### "ModuleNotFoundError: No module named 'equation_visualizer'"

**Solution:**
```bash
# Install in editable mode
pip install -e .

# Or use PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

#### "Permission denied" on RUN_STREAMLIT.sh

**Solution:**
```bash
chmod +x RUN_STREAMLIT.sh
./RUN_STREAMLIT.sh
```

#### "Python not found" error

**Solution:** Install Python 3.10+ from [python.org/downloads](https://www.python.org/downloads/)

#### Streamlit won't open in browser

**Solution:** Manually open: `http://localhost:8501`

#### Plots don't show in CLI

**Solution:** Use `--save` flag to save PNG instead:
```bash
python -m equation_visualizer.solver_cli \
  --equation "x^2 - 1 = 0" \
  --save output.png
```

#### Import errors after installation

**Solution:**
```bash
# Reinstall
pip install --force-reinstall -e .

# Or clear cache
rm -rf equation_visualizer.egg-info/
pip install -e .
```

### Getting Help

- **Issues:** Open an issue on GitHub
- **Questions:** Use GitHub Discussions
- **Email:** Contact the author

---

## 📄 License

This project is licensed under the MIT License.

```
MIT License

Copyright (c) 2025 MD Asif Khan

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

See [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- Built with [SymPy](https://www.sympy.org/) for symbolic mathematics
- Visualization powered by [Matplotlib](https://matplotlib.org/)
- Numerical computing with [NumPy](https://numpy.org/)
- Data handling with [Pandas](https://pandas.pydata.org/)
- Web interface built with [Streamlit](https://streamlit.io/)

---

## 📧 Contact

**Author:** MD Asif Khan

For questions, suggestions, or issues, please open an issue on GitHub.

---

**⭐ If you find this project helpful, please consider giving it a star on GitHub!**

---

**Made with ❤️ for the mathematics and programming community**
