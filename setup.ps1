$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (!(Test-Path .venv\Scripts\python.exe)) { py -3.14 -m venv .venv }
& .\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
if ($LASTEXITCODE) { throw 'Python setup failed' }
npm.cmd --prefix frontend ci
if ($LASTEXITCODE) { throw 'Check Node and npm installation' }
npm.cmd --prefix frontend run build
if ($LASTEXITCODE) { throw 'Frontend build failed' }
