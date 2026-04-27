#Requires -RunAsAdministrator
$ErrorActionPreference = "Stop"

$peerList = "time.google.com,0x8 time.cloudflare.com,0x8 pool.ntp.org,0x8 time.windows.com,0x8"

Write-Host "MONTRIX Time Sync Repair Assistant"
Write-Host "Проверка текущего статуса Windows Time Service..."
& w32tm /query /status

Write-Host ""
Write-Host "Настройка NTP-источников..."
& w32tm /config "/manualpeerlist:$peerList" /syncfromflags:manual /reliable:no /update

Write-Host ""
Write-Host "Перезапуск службы времени Windows..."
Restart-Service w32time -Force

Write-Host ""
Write-Host "Повторная синхронизация времени..."
& w32tm /resync /rediscover

Write-Host ""
Write-Host "Итоговый статус:"
& w32tm /query /status

Write-Host ""
Write-Host "Проверка offset относительно time.google.com:"
& w32tm /stripchart /computer:time.google.com /samples:5 /dataonly

Write-Host ""
Write-Host "Готово. Если индикатор помех = 0 и offset около миллисекунд/десятков миллисекунд, перезапустите MONTRIX runtime или дождитесь следующего polling cycle."