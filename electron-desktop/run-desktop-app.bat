@echo off
echo Starting HPV Medical Assistant Desktop App...

REM Check if dependencies are installed
if not exist "node_modules" (
    echo Dependencies not found. Installing...
    call install-electron.bat
    if %errorlevel% neq 0 (
        echo Failed to install dependencies!
        pause
        exit /b 1
    )
)

REM Check if Python/Streamlit is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH!
    echo Please install Python and ensure it's in your system PATH.
    pause
    exit /b 1
)

streamlit --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Streamlit is not installed!
    echo Please install Streamlit: pip install streamlit
    pause
    exit /b 1
)

echo Starting desktop application...
npm start

pause
