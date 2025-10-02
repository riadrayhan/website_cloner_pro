@echo off
title Enhanced Website Cloner - Build Script
color 0A

echo.
echo ========================================
echo   Enhanced Website Cloner Builder
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from python.org
    pause
    exit /b 1
)

echo [1/5] Python detected successfully
echo.

REM Create virtual environment
echo [2/5] Creating virtual environment...
python -m venv build_env
call build_env\Scripts\activate.bat

echo [3/5] Installing required packages...
pip install --upgrade pip
pip install -r requirements.txt

REM Install additional build dependencies
pip install pyinstaller>=6.0.0
pip install pillow>=10.0.0
pip install webdriver-manager>=4.0.0

echo [4/5] Building executable...
echo This may take several minutes...
python build_exe.py

echo [5/5] Build process completed!
echo.

REM Check if build was successful
if exist "dist\Enhanced-Website-Cloner.exe" (
    echo ========================================
    echo       BUILD SUCCESSFUL!
    echo ========================================
    echo.
    echo Executable location: dist\Enhanced-Website-Cloner.exe
    echo Installation guide: dist\Installation_Instructions.txt
    echo.
    echo The executable is ready for distribution!
    echo Users need Chrome browser installed to use it.
    echo.
) else (
    echo ========================================
    echo         BUILD FAILED!
    echo ========================================
    echo.
    echo Please check the error messages above.
    echo Make sure all dependencies are installed correctly.
    echo.
)

REM Cleanup
deactivate
echo Cleaning up temporary files...
rmdir /s /q build_env >nul 2>&1

echo.
echo Press any key to exit...
pause >nul