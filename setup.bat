@echo off
REM Privacy Cloak Quick Start Script for Windows

echo.
echo ===================================================
echo Privacy Cloak - Quick Setup
echo ===================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please download from https://www.python.org/downloads/
    exit /b 1
)

REM Check if Node.js is installed
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please download from https://nodejs.org/
    exit /b 1
)

echo [✓] Python and Node.js found
echo.

REM Backend setup
echo Setting up Backend...
cd backend
if not exist venv (
    echo  Creating virtual environment...
    python -m venv venv
)

echo  Activating virtual environment...
call venv\Scripts\activate.bat

echo  Installing dependencies...
pip install --quiet -r requirements.txt

echo  Creating .env file...
if not exist .env (
    copy .env.example .env
    echo  .env created from template
)

echo [✓] Backend ready
echo.

REM Frontend setup
cd ..\frontend
echo Setting up Frontend...

echo  Installing dependencies...
npm install --silent

echo  Creating .env.local file...
if not exist .env.local (
    copy .env.example .env.local
    echo  .env.local created from template
)

echo [✓] Frontend ready
echo.

REM Done
cd ..
echo ===================================================
echo Setup Complete!
echo ===================================================
echo.
echo To start the application:
echo.
echo Terminal 1 (Backend):
echo   cd backend
echo   venv\Scripts\activate.bat
echo   python main.py
echo.
echo Terminal 2 (Frontend):
echo   cd frontend
echo   npm run dev
echo.
echo Then visit: http://localhost:3000
echo.
pause
