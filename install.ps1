$ErrorActionPreference = "Stop"

Set-Location -LiteralPath $PSScriptRoot

function Write-Step {
    param([string]$Message)
    Write-Host ""
    Write-Host "==> $Message" -ForegroundColor Cyan
}

function Test-Command {
    param([string]$Name)
    return [bool](Get-Command $Name -ErrorAction SilentlyContinue)
}

function Install-WithWinget {
    param(
        [string]$DisplayName,
        [string]$PackageId
    )

    if (-not (Test-Command "winget")) {
        throw "winget is not installed. Please install App Installer from Microsoft Store, then run this file again."
    }

    Write-Step "Installing $DisplayName"
    winget install --id $PackageId --exact --silent --accept-package-agreements --accept-source-agreements
}

function Update-ProcessPath {
    $machinePath = [Environment]::GetEnvironmentVariable("Path", "Machine")
    $userPath = [Environment]::GetEnvironmentVariable("Path", "User")
    $env:Path = "$machinePath;$userPath"
}

function Ensure-Python {
    $pyLauncher = Get-Command py -ErrorAction SilentlyContinue
    if ($pyLauncher) {
        $versionOutput = & py -3.12 --version 2>$null
        if ($LASTEXITCODE -eq 0 -and $versionOutput -match "Python 3\.12") {
            Write-Step "Python 3.12 is already installed"
            return
        }
    }

    $python = Get-Command python -ErrorAction SilentlyContinue
    if ($python) {
        $versionOutput = & python --version 2>$null
        if ($LASTEXITCODE -eq 0 -and $versionOutput -match "Python 3\.12") {
            Write-Step "Python 3.12 is already installed"
            return
        }
    }

    Install-WithWinget "Python 3.12" "Python.Python.3.12"
}

function Ensure-Tool {
    param(
        [string]$CommandName,
        [string]$DisplayName,
        [string]$PackageId,
        [string[]]$ExtraPaths = @()
    )

    if (Test-Command $CommandName) {
        Write-Step "$DisplayName is already installed"
        return
    }

    foreach ($path in $ExtraPaths) {
        if (Test-Path -LiteralPath $path) {
            Write-Step "$DisplayName is already installed"
            return
        }
    }

    Install-WithWinget $DisplayName $PackageId
}

function Get-PythonCommand {
    if (Get-Command py -ErrorAction SilentlyContinue) {
        $versionOutput = & py -3.12 --version 2>$null
        if ($LASTEXITCODE -eq 0 -and $versionOutput -match "Python 3\.12") {
            return @("py", "-3.12")
        }
        return @("py", "-3")
    }

    if (Get-Command python -ErrorAction SilentlyContinue) {
        return @("python")
    }

    throw "Python was installed, but it is not available in this PowerShell session. Close this window and run the file again."
}

function Get-FreePort {
    foreach ($candidate in @(8000, 8001)) {
        $listener = Get-NetTCPConnection -LocalPort $candidate -State Listen -ErrorAction SilentlyContinue
        if (-not $listener) {
            return $candidate
        }
    }

    throw "Ports 8000 and 8001 are busy. Close the apps using them and run again."
}

function Invoke-ProjectPython {
    param(
        [string[]]$PythonCommand,
        [string[]]$Arguments
    )

    $command = $PythonCommand[0]
    $prefix = @()
    if ($PythonCommand.Length -gt 1) {
        $prefix = $PythonCommand[1..($PythonCommand.Length - 1)]
    }

    & $command @prefix @Arguments
}

Write-Step "Checking system requirements"
Ensure-Python
Update-ProcessPath
Ensure-Tool "yt-dlp" "yt-dlp" "yt-dlp.yt-dlp"
Update-ProcessPath
Ensure-Tool "ffmpeg" "FFmpeg" "Gyan.FFmpeg"
Update-ProcessPath
Ensure-Tool "tesseract" "Tesseract OCR" "UB-Mannheim.TesseractOCR" @("C:\Program Files\Tesseract-OCR\tesseract.exe")
Update-ProcessPath

$pythonCommand = Get-PythonCommand
$venvPath = Join-Path $PSScriptRoot "venv"
$venvPython = Join-Path $venvPath "Scripts\python.exe"

if (-not (Test-Path -LiteralPath $venvPython)) {
    Write-Step "Creating Python virtual environment"
    Invoke-ProjectPython -PythonCommand $pythonCommand -Arguments @("-m", "venv", $venvPath)
}
else {
    Write-Step "Python virtual environment already exists"
}

Write-Step "Installing Python dependencies"
& $venvPython -m pip install --upgrade pip
& $venvPython -m pip install -r (Join-Path $PSScriptRoot "requirements.txt")
& $venvPython -m pip install -e $PSScriptRoot

$port = Get-FreePort
$url = "http://127.0.0.1:$port"

Write-Step "Starting Video Goals Extractor"
Write-Host "Opening $url"
Write-Host "Press Ctrl+C in this window to stop the server."

Start-Process $url
& $venvPython -m uvicorn course_slide_extractor.web:app --host 127.0.0.1 --port $port
