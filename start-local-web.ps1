$ErrorActionPreference = "Stop"

Set-Location -LiteralPath $PSScriptRoot

$pythonCmd = ""
$pythonExtra = @()
$python = Get-Command python -ErrorAction SilentlyContinue
if ($python) {
    $pythonCmd = "python"
}
else {
    $py = Get-Command py -ErrorAction SilentlyContinue
    if (-not $py) {
        throw "Python is not installed. Install it first: winget install Python.Python.3.12"
    }
    $pythonCmd = "py"
    $pythonExtra = @("-3")
}

Write-Host "Installing/updating local package dependencies..."
& $pythonCmd @pythonExtra -m pip install -e .

$port = 8000
if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
    $port = 8001
}

$url = "http://127.0.0.1:$port"
Write-Host "Starting local web app on $url"
Write-Host "Press Ctrl+C to stop the server."

Start-Process $url
& $pythonCmd @pythonExtra -m uvicorn course_slide_extractor.web:app --reload --host 127.0.0.1 --port $port
