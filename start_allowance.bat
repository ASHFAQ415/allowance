@echo off
REM ALLOWANCE Desktop Dongle - Windows Startup Launcher
REM Place this in shell:startup OR run with --enable-startup to register via registry.

cd /d "%~dp0"

set SCRIPT=%~dp0scripts\allowance_tray.py
set BACKEND=%ALLOWANCE_BACKEND%
if "%BACKEND%"=="" set BACKEND=http://localhost:8000

set "PY311=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
set "PYW311=%LOCALAPPDATA%\Programs\Python\Python311\pythonw.exe"

if exist "%PY311%" (
    set "PYTHON_EXE=%PY311%"
    set "PYTHONW_EXE=%PYW311%"
) else (
    set "PYTHON_EXE=python"
    set "PYTHONW_EXE=pythonw"
)

:: Start the backend in a minimized window, then launch the tray
start "ALLOWANCE Backend" /min "%PYTHON_EXE%" "%~dp0scripts\dev_server.py"
ping -n 3 127.0.0.1 >nul

:: Launch the tray widget (no console window)
start "ALLOWANCE Tray" "%PYTHONW_EXE%" "%SCRIPT%"

