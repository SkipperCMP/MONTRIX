$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$frontend = Join-Path $root "ui\frontend"

if (-not (Test-Path $frontend)) {
    Write-Error "Не найдена папка frontend: $frontend"
}

Set-Location $frontend

if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
    Write-Error "Node.js не найден в PATH."
}

if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
    Write-Error "npm не найден в PATH."
}

Write-Host ""
Write-Host "== MONTRIX UI DEV ==" -ForegroundColor Cyan
Write-Host "Папка: $frontend"
Write-Host "Адрес: http://127.0.0.1:5173/"
Write-Host ""

npm run dev -- --host 127.0.0.1