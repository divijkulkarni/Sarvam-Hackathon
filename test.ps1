$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
& .\.venv\Scripts\python.exe -m pytest backend -q
if ($LASTEXITCODE) { throw 'Backend tests failed' }
& .\.venv\Scripts\ruff.exe check backend
if ($LASTEXITCODE) { throw 'Lint failed' }
foreach ($task in 'lint','build','test') {
 npm.cmd --prefix frontend run $task
 if ($LASTEXITCODE) { throw "Frontend $task failed" }
}
