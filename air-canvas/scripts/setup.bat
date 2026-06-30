@echo off
REM Air Canvas — Windows Environment Setup
echo ^> Creating Python virtual environment...
python -m venv venv
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Python not found. Please install Python 3.11+.
    exit /b 1
)

echo ^> Activating virtual environment...
call venv\Scripts\activate.bat

echo ^> Installing dependencies...
pip install -r backend\requirements.txt

echo.
echo === Setup complete ===
echo Run scripts\run_dev.bat to start the server.
pause
