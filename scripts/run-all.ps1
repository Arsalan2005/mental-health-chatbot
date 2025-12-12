<#!
.SYNOPSIS
    Single-point dev runner for Mental Health Chatbot (backend + API + Blazor UI).

.DESCRIPTION
    - Prepares a local Python venv in .venv and installs requirements.txt
    - Starts FastAPI backend (backend.main) on http://localhost:8000
    - Starts auxiliary API (api.main) on http://localhost:8010
    - Runs Blazor WebAssembly frontend (ChatbotUI)

.PARAMETER SkipInstall
    Skips creating/updating the Python virtual environment and pip install.

.EXAMPLE
    ./scripts/run-all.ps1

.EXAMPLE
    ./scripts/run-all.ps1 -SkipInstall
#>

[CmdletBinding()]
param(
  [switch]$SkipInstall
)

function Write-Section($text) { Write-Host "`n=== $text ===" -ForegroundColor Cyan }
function Resolve-RepoRoot { Split-Path $PSScriptRoot -Parent }

$ErrorActionPreference = 'Stop'
$repo = Resolve-RepoRoot
Set-Location $repo

Write-Section "Environment"
Write-Host "Repo: $repo"

# Ensure Python venv
$venvPath = Join-Path $repo '.venv'
$venvPy = Join-Path $venvPath 'Scripts/python.exe'

function Get-PythonCmd {
  param([string]$venvPy)
  if (Test-Path $venvPy) { return "`"$venvPy`"" }
  if (Get-Command py -ErrorAction SilentlyContinue) { return "py -3" }
  if (Get-Command python -ErrorAction SilentlyContinue) { return "python" }
  throw "Python 3 not found. Install Python 3 and re-run."
}

if (-not $SkipInstall) {
  Write-Section "Python setup (.venv)"
  if (-not (Test-Path $venvPy)) {
    Write-Host "Creating virtual environment at .venv" -ForegroundColor Yellow
    if (Get-Command py -ErrorAction SilentlyContinue) {
      py -3 -m venv .venv
    } elseif (Get-Command python -ErrorAction SilentlyContinue) {
      python -m venv .venv
    } else {
      throw "Python 3 not found. Install Python 3 and re-run."
    }
  }
  Write-Host "Installing requirements" -ForegroundColor Yellow
  & $venvPy -m pip install --upgrade pip > $null
  & $venvPy -m pip install -r (Join-Path $repo 'requirements.txt')
}

# Start backend (port 8000) and API (port 8010) in separate windows
Write-Section "Starting Python services"

function Start-ServiceWindow([string]$title,[string]$command) {
  $psCmd = "`$host.UI.RawUI.WindowTitle = '$title'; $command; Read-Host 'Press Enter to close'"
  Start-Process -FilePath "powershell" -ArgumentList "-NoProfile","-ExecutionPolicy","Bypass","-Command",$psCmd -WorkingDirectory $repo | Out-Null
}

$pyCmd = Get-PythonCmd -venvPy $venvPy
$backendCmd = "$pyCmd -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload"
$apiCmd     = "$pyCmd -m uvicorn api.main:app --host 0.0.0.0 --port 8010 --reload"

Start-ServiceWindow "MH Backend :8000" $backendCmd
Start-ServiceWindow "MH API     :8010" $apiCmd

# Run Blazor frontend in a separate window so this script returns
Write-Section "Running Blazor UI"
$proj = Join-Path $repo 'frontend/ChatbotUI/ChatbotUI.csproj'
if (-not (Test-Path $proj)) { throw "Could not find ChatbotUI project at $proj" }

$uiCmd = "dotnet run --project `"$proj`""
Start-ServiceWindow "MH Blazor UI" $uiCmd

Write-Host "\nLaunched services:" -ForegroundColor Green
Write-Host " - Backend: http://localhost:8000" -ForegroundColor Green
Write-Host " - API    : http://localhost:8010" -ForegroundColor Green
Write-Host " - UI     : https://localhost:5001 (dev server)" -ForegroundColor Green
