@echo off
setlocal EnableExtensions

set "SCRIPT_DIR=%~dp0"
for %%I in ("%SCRIPT_DIR%..") do set "PROJECT_ROOT=%%~fI"
set "PYTHON_EXE=%PYTHON_EXE%"
if not defined PYTHON_EXE set "PYTHON_EXE=python"

pushd "%PROJECT_ROOT%" >nul || (
  echo [ERROR] Cannot enter project root: "%PROJECT_ROOT%"
  exit /b 1
)

if not exist "scripts\tree_dump.py" (
  echo [ERROR] Missing file: scripts\tree_dump.py
  popd >nul
  exit /b 1
)

echo == MONTRIX tree dump ==
echo Project root: %CD%
"%PYTHON_EXE%" "scripts\tree_dump.py" . --output project_tree.txt
set "EXIT_CODE=%ERRORLEVEL%"

popd >nul
if not "%EXIT_CODE%"=="0" (
  echo [ERROR] tree dump failed with exit code %EXIT_CODE%
  exit /b %EXIT_CODE%
)

echo [OK] project_tree.txt generated successfully.
exit /b 0
