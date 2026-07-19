$ErrorActionPreference = "Stop"
$env:PYTHONUTF8 = "1"

$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $repoRoot

$versionCheck = "import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)"
if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 -c $versionCheck
    if ($LASTEXITCODE -ne 0) {
        throw "Camunda Quest Academy requires Python 3.11 or newer."
    }
    & py -3 -m venv .venv
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    & python -c $versionCheck
    if ($LASTEXITCODE -ne 0) {
        throw "Camunda Quest Academy requires Python 3.11 or newer."
    }
    & python -m venv .venv
} else {
    throw "Python 3.11 or newer was not found."
}

$venvPython = Join-Path $repoRoot ".venv\Scripts\python.exe"
& $venvPython -m pip install --upgrade pip
& $venvPython -m pip install -r requirements.txt
& $venvPython -m pip install -r requirements-dev.txt

if (-not (Test-Path -LiteralPath ".env")) {
    Copy-Item -LiteralPath ".env.example" -Destination ".env"
}

& $venvPython -m app.scripts.init_db
& $venvPython -m app.seed.load

Write-Host "Setup complete. Start with: .\.venv\Scripts\python.exe -m uvicorn app.main:app"
