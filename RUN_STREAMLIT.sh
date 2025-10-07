#!/bin/bash
# ════════════════════════════════════════════════════════════════
# EQUATION VISUALIZER - ONE-CLICK STREAMLIT LAUNCHER
# ════════════════════════════════════════════════════════════════
# This script handles EVERYTHING for you:
#   ✓ Creates virtual environment (if needed)
#   ✓ Installs all dependencies (if needed)
#   ✓ Launches the Streamlit web app
#
# Just run: ./RUN_STREAMLIT.sh
# ════════════════════════════════════════════════════════════════

set -e  # Exit on any error

clear
echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                                                                ║"
echo "║         🎯 EQUATION VISUALIZER - WEB APP LAUNCHER 🎯          ║"
echo "║                                                                ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Navigate to project root
cd "$(dirname "$0")"
PROJECT_DIR="$(pwd)"

echo "📁 Project Location: $PROJECT_DIR"
echo ""

# ════════════════════════════════════════════════════════════════
# STEP 1: Check Python Installation
# ════════════════════════════════════════════════════════════════
echo "─────────────────────────────────────────────────────────────────"
echo "STEP 1: Checking Python installation..."
echo "─────────────────────────────────────────────────────────────────"

if ! command -v python3 &> /dev/null; then
    echo "❌ ERROR: Python 3 is not installed!"
    echo ""
    echo "Please install Python 3.10 or higher from:"
    echo "  → https://www.python.org/downloads/"
    echo ""
    exit 1
fi

PYTHON_VERSION=$(python3 --version)
echo "✅ Found: $PYTHON_VERSION"
echo ""
sleep 1

# ════════════════════════════════════════════════════════════════
# STEP 2: Virtual Environment Setup
# ════════════════════════════════════════════════════════════════
echo "─────────────────────────────────────────────────────────────────"
echo "STEP 2: Setting up virtual environment..."
echo "─────────────────────────────────────────────────────────────────"

if [ ! -d ".venv" ]; then
    echo "Creating new virtual environment..."
    python3 -m venv .venv
    echo "✅ Virtual environment created successfully"
else
    echo "✅ Virtual environment already exists"
fi
echo ""
sleep 1

# Activate virtual environment
echo "Activating virtual environment..."
source .venv/bin/activate
echo "✅ Virtual environment activated"
echo ""
sleep 1

# ════════════════════════════════════════════════════════════════
# STEP 3: Install Dependencies
# ════════════════════════════════════════════════════════════════
echo "─────────────────────────────────────────────────────────────────"
echo "STEP 3: Installing dependencies..."
echo "─────────────────────────────────────────────────────────────────"

# Check if requirements are already installed
NEEDS_INSTALL=false

if ! python -c "import streamlit" 2>/dev/null; then
    NEEDS_INSTALL=true
fi

if ! python -c "import equation_visualizer" 2>/dev/null; then
    NEEDS_INSTALL=true
fi

if [ "$NEEDS_INSTALL" = true ]; then
    echo "Installing required packages (this may take 1-2 minutes)..."
    echo ""

    # Upgrade pip first
    pip install --quiet --upgrade pip

    # Install requirements
    if [ -f "requirements.txt" ]; then
        pip install --quiet -r requirements.txt
    fi

    # Install package in editable mode
    pip install --quiet -e .

    echo ""
    echo "✅ All dependencies installed successfully"
else
    echo "✅ All dependencies already installed"
fi
echo ""
sleep 1

# ════════════════════════════════════════════════════════════════
# STEP 4: Final Verification
# ════════════════════════════════════════════════════════════════
echo "─────────────────────────────────────────────────────────────────"
echo "STEP 4: Verifying installation..."
echo "─────────────────────────────────────────────────────────────────"

if python -c "import equation_visualizer, streamlit" 2>/dev/null; then
    echo "✅ All modules verified successfully"
else
    echo "❌ Verification failed. Reinstalling..."
    pip install --quiet --force-reinstall -e .
    echo "✅ Reinstallation complete"
fi
echo ""
sleep 1

# ════════════════════════════════════════════════════════════════
# STEP 5: Launch Streamlit
# ════════════════════════════════════════════════════════════════
clear
echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                                                                ║"
echo "║                  🚀 LAUNCHING WEB APP! 🚀                     ║"
echo "║                                                                ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "The app will open automatically in your web browser at:"
echo ""
echo "    🌐 http://localhost:8501"
echo ""
echo "─────────────────────────────────────────────────────────────────"
echo "✨ FEATURES AVAILABLE:"
echo "─────────────────────────────────────────────────────────────────"
echo ""
echo "  📊 Plot Functions"
echo "     • Single equation with Taylor approximation"
echo "     • Multiple equations comparison"
echo "     • Download plots as PNG"
echo "     • Export data as CSV"
echo ""
echo "  🧮 Solve Equations"
echo "     • Polynomial equations (linear, quadratic, cubic, quartic)"
echo "     • Linear systems (2D and 3D visualization)"
echo "     • Step-by-step solutions"
echo "     • Geometric analysis for quadratics"
echo ""
echo "─────────────────────────────────────────────────────────────────"
echo ""
echo "💡 TIP: Use '^' for powers (e.g., x^2, x^3)"
echo ""
echo "⚠️  To stop the server: Press Ctrl+C in this terminal"
echo ""
echo "─────────────────────────────────────────────────────────────────"
echo ""
sleep 3

# Set PYTHONPATH to ensure imports work
export PYTHONPATH="$PROJECT_DIR:${PYTHONPATH}"

# Launch Streamlit with optimized settings
streamlit run equation_visualizer/streamlit_app.py \
    --browser.gatherUsageStats false \
    --server.headless false
