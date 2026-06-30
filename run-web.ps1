$ErrorActionPreference = "Stop"

Set-Location -LiteralPath $PSScriptRoot

$port = 8000
if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
    $port = 8001
}

$python = Get-Command python -ErrorAction SilentlyContinue
if ($python) {
    python -m uvicorn course_slide_extractor.web:app --reload --host 127.0.0.1 --port $port
}
else {
    py -3 -m uvicorn course_slide_extractor.web:app --reload --host 127.0.0.1 --port $port
}
