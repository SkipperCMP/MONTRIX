@echo off
setlocal

for %%I in ("%~dp0..") do set ROOT=%%~fI
cd /d "%ROOT%"

echo.
echo == MONTRIX DEV ==
echo ROOT: %ROOT%
echo API:  http://127.0.0.1:8000/
echo UI:   http://127.0.0.1:5173/
echo FRONTEND DIR: ui\frontend
echo LAUNCH: npm run dev -- --host 127.0.0.1
echo.

npm run dev

endlocal
