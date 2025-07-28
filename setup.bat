@echo off
echo ========================================
echo Bilingual Transcription System Setup
echo ========================================
echo.

echo Installing Python dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Error installing Python dependencies
    pause
    exit /b 1
)

echo.
echo Installing Node.js dependencies...
cd transcribing-system
npm install --legacy-peer-deps
if %errorlevel% neq 0 (
    echo Error installing Node.js dependencies
    pause
    exit /b 1
)

echo.
echo Setup completed successfully!
echo.
echo To start the application:
echo 1. Run: python app.py (for backend)
echo 2. Run: cd transcribing-system && npm run dev (for frontend)
echo.
pause 