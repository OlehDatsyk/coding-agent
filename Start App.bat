@echo off
setlocal enabledelayedexpansion
title Coding Agent - Startup
cd /d "%~dp0"

echo ============================================================
echo   Coding Agent - Windows Startup (Was made by Oleh Datsyk)
echo ============================================================
echo.

REM --- 1. Check Python is installed ------------------------------------
echo [1/6] Checking for Python...
where python >nul 2>nul
if errorlevel 1 (
    echo.
    echo ERROR: Python was not found on your system.
    echo Please install Python 3.12 or newer from https://www.python.org/downloads/
    echo IMPORTANT: During installation, check the box "Add Python to PATH".
    echo.
    pause
    exit /b 1
)
python --version
echo Python found.
echo.

REM --- 2. Check / create virtual environment ----------------------------
echo [2/6] Checking for virtual environment...
if not exist ".venv\Scripts\python.exe" (
    echo No virtual environment found. Creating one now...
    python -m venv .venv
    if errorlevel 1 (
        echo.
        echo ERROR: Failed to create the virtual environment.
        pause
        exit /b 1
    )
    echo Virtual environment created.
) else (
    echo Virtual environment already exists.
)
echo.

REM --- 3. Activate virtual environment -----------------------------------
echo [3/6] Activating virtual environment...
call ".venv\Scripts\activate.bat"
if errorlevel 1 (
    echo.
    echo ERROR: Failed to activate the virtual environment.
    pause
    exit /b 1
)
echo Virtual environment activated.
echo.

REM --- 4. Install dependencies if missing ---------------------------------
echo [4/6] Checking dependencies...
python -c "import fastapi, uvicorn, openai, pydantic" >nul 2>nul
if errorlevel 1 (
    echo Installing dependencies from requirements.txt. This may take a minute...
    python -m pip install --upgrade pip >nul
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo ERROR: Failed to install dependencies. Check your internet connection.
        pause
        exit /b 1
    )
    echo Dependencies installed successfully.
) else (
    echo Dependencies already installed.
)
echo.

REM --- 5. Check .env file --------------------------------------------------
echo [5/6] Checking configuration...
if not exist ".env" (
    echo No .env file found. Creating one from .env.example...
    copy ".env.example" ".env" >nul
    echo.
    echo ============================================================
    echo   ACTION REQUIRED
    echo   A new .env file was created for you.
    echo   Open .env in VS Code and add your OpenAI API key, then
    echo   run this script again.
    echo ============================================================
    echo.
    pause
    exit /b 0
)

findstr /C:"OPENAI_API_KEY=sk-your-key-here" ".env" >nul 2>nul
if not errorlevel 1 (
    echo.
    echo ============================================================
    echo   WARNING: It looks like your OpenAI API key has not been
    echo   set yet. Open the .env file and replace:
    echo       OPENAI_API_KEY=sk-your-key-here
    echo   with your real API key from:
    echo       https://platform.openai.com/api-keys
    echo   The app will still start, but agent requests will fail
    echo   until a valid key is set.
    echo ============================================================
    echo.
)
echo Configuration check complete.
echo.

REM --- 6. Launch the application -------------------------------------------
echo [6/6] Starting Coding Agent...
echo The app will be available at: http://127.0.0.1:8000
echo Press CTRL+C in this window to stop the server.
echo.
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

if errorlevel 1 (
    echo.
    echo ============================================================
    echo   The application exited with an error. See the messages
    echo   above for details. This window will stay open so you can
    echo   read them.
    echo ============================================================
    pause
)

endlocal
