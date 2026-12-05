$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
$env:PYTHONPATH = Join-Path (Get-Location) 'src'
python -m pytest
if ($LASTEXITCODE -ne 0) { throw 'Tests failed' }
python -m shiftguard.cli audit
if ($LASTEXITCODE -ne 0) { throw 'Audit failed' }
