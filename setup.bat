@echo off
echo ============================================================
echo   Voice AI Agent - Setup Script
echo ============================================================

echo.
echo [1/4] Setting up Python virtual environment...
cd backend
python -m venv venv
call venv\Scripts\activate

echo.
echo [2/4] Installing Python dependencies...
pip install -r requirements.txt

echo.
echo [3/4] Creating .env file from template...
if not exist .env (
    copy .env.example .env
    echo Created backend\.env — please add your GOOGLE_API_KEYS before running.
) else (
    echo backend\.env already exists, skipping.
)

cd ..

echo.
echo [4/4] Installing Node.js dependencies...
cd frontend
call npm install
cd ..

echo.
echo ============================================================
echo   Setup complete!
echo   Next steps:
echo     1. Edit backend\.env and add your GOOGLE_API_KEYS
echo     2. Run:  run.bat
echo ============================================================
pause
