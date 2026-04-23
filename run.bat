@echo off
echo ==========================================
echo Voice AI Agent - Starting Servers
echo ==========================================
echo.

echo Starting Backend Server...
cd backend
start cmd /k "call venv\Scripts\activate.bat && python main.py"
cd ..

echo Waiting for backend to start...
timeout /t 3 /nobreak >nul

echo Starting Frontend Server...
cd frontend
start cmd /k "npm start"
cd ..

echo.
echo ==========================================
echo Servers Running!
echo ==========================================
echo Backend:  http://localhost:5000
echo Frontend: http://localhost:3000
echo.
echo Close the command windows to stop the servers
echo.
pause
