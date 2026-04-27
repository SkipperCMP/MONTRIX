@echo off
setlocal

set "SCRIPT_DIR=%~dp0"
set "PROJECT_ROOT=%SCRIPT_DIR%.."

python "%SCRIPT_DIR%package_project_zip.py" --project-root "%PROJECT_ROOT%"

if errorlevel 1 (
    echo.
    echo Packaging failed.
    pause
    exit /b 1
)

echo.
echo Done.
pause
