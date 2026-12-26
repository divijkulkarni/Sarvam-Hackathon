param([ValidateRange(1024,65535)][int]$Port = 8765)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (!(Test-Path frontend\dist\index.html) -or !(Test-Path .venv\Scripts\python.exe)) { throw 'Run .\setup.ps1 first' }
if (Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue) { throw "Port $Port already in use. Check http://127.0.0.1:$Port" }
& .\.venv\Scripts\python.exe -c "from backend.main import config; print('Live key present' if config()['configured'] else 'Sample only. Configure .env for live use.')"
if ($LASTEXITCODE) { throw 'Check .env and run setup.ps1' }
Write-Host "VoiceBench AI http://127.0.0.1:$Port   API http://127.0.0.1:$Port/docs"
& .\.venv\Scripts\python.exe -m uvicorn backend.main:app --port $Port --host 127.0.0.1

if ($LASTEXITCODE) { throw 'Server exited with an error' }
