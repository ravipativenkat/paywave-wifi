@echo off
echo.
echo ========================================
echo   PayWave WiFi - Setup and Run
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed.
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo [1/3] Installing dependencies...
pip install -r requirements.txt --quiet

echo [2/3] Starting PayWave WiFi Server...
echo.
echo  Open your browser at:
echo  http://localhost:5000
echo.
echo  Shopkeeper Dashboard:
echo  http://localhost:5000/shopkeeper
echo.
echo  Demo Customer Scan:
echo  http://localhost:5000/scan/SHOP001
echo.
echo  Press Ctrl+C to stop the server
echo.

cd backend
python app.py
pause
