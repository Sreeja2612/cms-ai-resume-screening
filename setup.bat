@echo off
REM Setup script for CMS AI Resume Screening Pilot (Windows)
REM Creates virtual environment and installs dependencies

echo.
echo ============================================
echo CMS AI Resume Screening Pilot - Setup
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org
    echo.
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo Python found:
python --version
echo.

REM Create virtual environment
if exist "venv" (
    echo Virtual environment already exists at: venv\
    echo.
    set /p continue="Do you want to recreate it? (y/n): "
    if /i not "!continue!"=="y" (
        echo Skipping virtual environment creation.
    ) else (
        echo Removing existing virtual environment...
        rmdir /s /q venv
        echo Creating new virtual environment...
        python -m venv venv
        if errorlevel 1 (
            echo ERROR: Failed to create virtual environment
            pause
            exit /b 1
        )
        echo Virtual environment created successfully.
    )
) else (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo Virtual environment created successfully.
)

echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)
echo Virtual environment activated.
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip
if errorlevel 1 (
    echo WARNING: Failed to upgrade pip (continuing anyway)
)
echo.

REM Install requirements
echo Installing dependencies from requirements.txt...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo.
echo Dependencies installed successfully.
echo.

REM Verify installation
echo Verifying installation...
python -c "import streamlit; print('✓ Streamlit installed')" 2>nul
if errorlevel 1 (
    echo WARNING: Streamlit not verified
) else (
    echo ✓ Core dependencies verified
)
echo.

echo ============================================
echo Setup Complete!
echo ============================================
echo.
echo Next steps:
echo   1. Run the application: run_app.bat
echo   2. Or run demo: python -m src.main --demo
echo.
echo The virtual environment is now active.
echo You can work in the project, and use:
echo   deactivate  - to deactivate the virtual environment
echo   run_app.bat - to start the Streamlit dashboard
echo.

pause
