@echo off
REM Blockchain Integration Setup Script for Windows
REM This script helps set up the Algorand blockchain integration

echo Setting up Algorand Blockchain Integration...
echo.

REM Check if .env exists
if exist ".env" (
    echo [OK] .env file found
) else (
    echo [WARNING] .env file not found
    echo Creating .env from template...
    copy .env.example .env
    echo [OK] Created .env file
    echo.
    echo [WARNING] IMPORTANT: Edit .env and add your ALGORAND_MNEMONIC
    echo    notepad .env
    echo.
)

REM Check if contracts directory exists
if exist "..\..\contracts" (
    echo [OK] Contracts directory found
) else (
    echo [ERROR] Contracts directory not found at ..\..\contracts
    echo    Make sure you're running this from the backend directory
    exit /b 1
)

REM Check if ARC56 spec exists
if exist "..\..\contracts\RiskPassportApp.arc56.json" (
    echo [OK] Contract ARC56 spec found
) else (
    echo [ERROR] RiskPassportApp.arc56.json not found
    echo    Expected at: ..\..\contracts\RiskPassportApp.arc56.json
    exit /b 1
)

REM Install Python dependencies
echo.
echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo [OK] Setup complete!
echo.
echo Next steps:
echo 1. Edit .env and add your ALGORAND_MNEMONIC
echo 2. Run: python main.py
echo 3. Check logs for blockchain connection status
echo.
echo Test endpoints:
echo   - Health: http://localhost:8000/health
echo   - Blockchain stats: http://localhost:8000/blockchain/stats
echo   - Blockchain logs: http://localhost:8000/blockchain

pause
