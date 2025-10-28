@echo off
echo Installing HPV Medical Assistant Desktop App...

REM Check if Node.js is installed
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Node.js is not installed!
    echo Please install Node.js from https://nodejs.org/
    echo Then run this script again.
    pause
    exit /b 1
)

echo Node.js found: 
node --version

REM Install Electron and dependencies
echo Installing Electron and dependencies...
call npm install

if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies!
    echo Please check your internet connection and try again.
    pause
    exit /b 1
)

echo.
echo ✅ Installation completed successfully!
echo.
echo To run the desktop app:
echo   npm start
echo.
echo To build executable:
echo   npm run build-win
echo.
pause
