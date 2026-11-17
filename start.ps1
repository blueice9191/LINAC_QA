$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
& .\.venv\Scripts\python scripts/database.py start
if ($LASTEXITCODE -ne 0) { throw 'Database startup failed.' }
& .\.venv\Scripts\python manage.py migrate --noinput
if ($LASTEXITCODE -ne 0) { throw 'Migrations failed.' }
& .\.venv\Scripts\python manage.py runserver 127.0.0.1:8000 --noreload
