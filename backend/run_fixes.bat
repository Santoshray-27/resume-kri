@echo off
REM ResumeForge Pro: Windows One-Click Fix
REM This file sets the correct code page and runs the fix suite

echo Setting Code Page to UTF-8...
chcp 65001 > nul

echo Starting ResumeForge Pro Automation...
echo Logs will be saved to fix_report.txt

python windows_fix_everything.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ----------------------------------------------------
    echo CRITICAL ERROR DETECTED DURING AUTOMATION
    echo Please check fix_report.txt for details.
    echo ----------------------------------------------------
) else (
    echo.
    echo ----------------------------------------------------
    echo SUCCESS: Automation Suite Completed!
    echo ----------------------------------------------------
)

pause
