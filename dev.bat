@echo off
setlocal

:: Move to repository root directory
cd /d "%~dp0"

:: Check if virtual environment exists
if not exist ".venv\Scripts\python.exe" (
    echo [dev] Virtual environment not found. Creating .venv...
    where py >nul 2>nul
    if %errorlevel%==0 (
        py -m venv .venv
    ) else (
        python -m venv .venv
    )
    if errorlevel 1 (
        echo [dev] Error: Failed to create virtual environment. Ensure Python is installed and added to PATH.
        exit /b 1
    )
)

:: Check if dependencies are installed
if not exist ".venv\Scripts\pytest.exe" (
    echo [dev] Installing dependencies from requirements.txt...
    .venv\Scripts\python.exe -m pip install --upgrade pip
    .venv\Scripts\python.exe -m pip install -r requirements.txt
)

:: Default action to 'run' if no argument provided
set ACTION=%1
if "%ACTION%"=="" set ACTION=run

:: Set PYTHONPATH so package modules resolve properly
set PYTHONPATH=.

if /i "%ACTION%"=="run" (
    echo [dev] Running fancycopy application...
    .venv\Scripts\python.exe main.py %2 %3 %4 %5
) else if /i "%ACTION%"=="test" (
    echo [dev] Running unit tests with pytest...
    .venv\Scripts\python.exe -m pytest tests/ %2 %3 %4 %5
) else if /i "%ACTION%"=="build" (
    echo [dev] Building standalone executable...
    .venv\Scripts\python.exe build.py
) else if /i "%ACTION%"=="install" (
    echo [dev] Syncing dependencies from requirements.txt...
    .venv\Scripts\python.exe -m pip install -r requirements.txt
) else (
    echo [dev] Unknown action: %ACTION%
    echo Usage: dev [run / test / build / install]
    exit /b 1
)
