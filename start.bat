@echo off
echo ========================================
echo Bilingual Transcription System
echo ========================================
echo.

echo Starting Flask backend server...
start "Backend Server" cmd /k "python app.py"

echo Waiting for backend to start...
timeout /t 3 /nobreak > nul

echo Starting React frontend server...
cd transcribing-system
start "Frontend Server" cmd /k "npm run dev"

echo.
echo Servers are starting...
echo Backend: http://localhost:5000
echo Frontend: http://localhost:5173
echo.
echo Press any key to close this window...
pause > nul 