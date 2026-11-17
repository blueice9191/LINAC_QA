$ErrorActionPreference = 'Stop'
$qaRoot = Split-Path $PSScriptRoot -Parent
Set-Location $qaRoot
$qaServers = Get-CimInstance Win32_Process | Where-Object {
    $_.CommandLine -match 'manage\.py runserver 127\.0\.0\.1:8000 --noreload' -and
    ($_.ExecutablePath -eq "$qaRoot\.venv\Scripts\python.exe" -or $_.ExecutablePath -eq 'C:\Python313\python.exe')
}
foreach ($qaProcess in $qaServers) { Stop-Process -Id $qaProcess.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Process -FilePath "$qaRoot\.venv\Scripts\python.exe" -ArgumentList @('-u','manage.py','runserver','127.0.0.1:8000','--noreload') -WorkingDirectory $qaRoot -WindowStyle Hidden -RedirectStandardOutput "$qaRoot\.runtime\web-output.log" -RedirectStandardError "$qaRoot\.runtime\web-error.log"
Write-Output 'Local preview restarted.'
