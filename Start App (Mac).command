#!/usr/bin/env bash
# Coding Agent - macOS Startup Script
# Double-click this file (or run it) to set up and launch the app.

set -uo pipefail
cd "$(dirname "$0")"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo "=========================================================="
echo "  Coding Agent - macOS Startup (Was made by Oleh Datsyk)"
echo "=========================================================="
echo ""

# --- 1. Check Python is installed --------------------------------------
echo "[1/6] Checking for Python..."
PYTHON_BIN=""
for candidate in python3.13 python3.12 python3; do
    if command -v "$candidate" >/dev/null 2>&1; then
        PYTHON_BIN="$candidate"
        break
    fi
done

if [ -z "$PYTHON_BIN" ]; then
    echo -e "${RED}ERROR: Python 3 was not found on your system.${NC}"
    echo "Install it from https://www.python.org/downloads/ (or 'brew install python')"
    echo "then run this script again."
    read -n 1 -s -r -p "Press any key to close this window..."
    exit 1
fi
echo "Found $($PYTHON_BIN --version)"
echo ""

# --- 2. Check / create virtual environment -------------------------------
echo "[2/6] Checking for virtual environment..."
if [ ! -f ".venv/bin/python" ]; then
    echo "No virtual environment found. Creating one now..."
    "$PYTHON_BIN" -m venv .venv
    if [ $? -ne 0 ]; then
        echo -e "${RED}ERROR: Failed to create the virtual environment.${NC}"
        read -n 1 -s -r -p "Press any key to close this window..."
        exit 1
    fi
    echo "Virtual environment created."
else
    echo "Virtual environment already exists."
fi
echo ""

# --- 3. Activate virtual environment ---------------------------------------
echo "[3/6] Activating virtual environment..."
# shellcheck disable=SC1091
source ".venv/bin/activate"
echo "Virtual environment activated."
echo ""

# --- 4. Install dependencies if missing -----------------------------------
echo "[4/6] Checking dependencies..."
if ! python -c "import fastapi, uvicorn, openai, pydantic" >/dev/null 2>&1; then
    echo "Installing dependencies from requirements.txt. This may take a minute..."
    python -m pip install --upgrade pip >/dev/null
    python -m pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo -e "${RED}ERROR: Failed to install dependencies. Check your internet connection.${NC}"
        read -n 1 -s -r -p "Press any key to close this window..."
        exit 1
    fi
    echo "Dependencies installed successfully."
else
    echo "Dependencies already installed."
fi
echo ""

# --- 5. Check .env file -----------------------------------------------------
echo "[5/6] Checking configuration..."
if [ ! -f ".env" ]; then
    echo "No .env file found. Creating one from .env.example..."
    cp ".env.example" ".env"
    echo ""
    echo -e "${YELLOW}============================================================${NC}"
    echo -e "${YELLOW}  ACTION REQUIRED${NC}"
    echo "  A new .env file was created for you."
    echo "  Open .env in VS Code and add your OpenAI API key, then"
    echo "  run this script again."
    echo -e "${YELLOW}============================================================${NC}"
    echo ""
    read -n 1 -s -r -p "Press any key to close this window..."
    exit 0
fi

if grep -q "OPENAI_API_KEY=sk-your-key-here" ".env"; then
    echo ""
    echo -e "${YELLOW}============================================================${NC}"
    echo -e "${YELLOW}  WARNING: Your OpenAI API key has not been set yet.${NC}"
    echo "  Open the .env file and replace:"
    echo "      OPENAI_API_KEY=sk-your-key-here"
    echo "  with your real API key from:"
    echo "      https://platform.openai.com/api-keys"
    echo "  The app will still start, but agent requests will fail"
    echo "  until a valid key is set."
    echo -e "${YELLOW}============================================================${NC}"
    echo ""
fi
echo "Configuration check complete."
echo ""

# --- 6. Launch the application ---------------------------------------------
echo "[6/6] Starting Coding Agent..."
echo -e "${GREEN}The app will be available at: http://127.0.0.1:8000${NC}"
echo "Press CTRL+C in this window to stop the server."
echo ""
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

STATUS=$?
if [ $STATUS -ne 0 ]; then
    echo ""
    echo -e "${RED}============================================================${NC}"
    echo -e "${RED}  The application exited with an error (code $STATUS).${NC}"
    echo "  See the messages above for details."
    echo -e "${RED}============================================================${NC}"
    read -n 1 -s -r -p "Press any key to close this window..."
fi
