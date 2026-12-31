$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (!(Test-Path .env)) { Copy-Item .env.example .env }
py -3.12 -m venv .venv
if ($LASTEXITCODE) { throw "Install Python 3.12 x64 with the Python launcher" }
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
if ($LASTEXITCODE) { throw "Dependency installation failed" }
& .\.venv\Scripts\python.exe prepare_model.py
if ($LASTEXITCODE) { throw "Check network and rerun setup for MiniLM" }
