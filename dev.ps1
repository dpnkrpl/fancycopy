<#
.SYNOPSIS
    Development helper script for fancycopy on Windows (PowerShell).

.DESCRIPTION
    Manages virtual environment setup, runs the application, executes unit tests,
    or builds the standalone executable.

.EXAMPLE
    .\dev.ps1
    .\dev.ps1 test
    .\dev.ps1 build
    .\dev.ps1 install
#>

[CmdletBinding()]
param (
    [Parameter(Position=0)]
    [ValidateSet("run", "test", "build", "install")]
    [string]$Action = "run",

    [Parameter(ValueFromRemainingArguments=$true)]
    [string[]]$ExtraArgs
)

$ErrorActionPreference = "Stop"
$ProjectRoot = $PSScriptRoot

Set-Location $ProjectRoot

$VenvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$VenvPip    = Join-Path $ProjectRoot ".venv\Scripts\pip.exe"

# Ensure virtual environment exists
if (-not (Test-Path $VenvPython)) {
    Write-Host "[dev] Virtual environment not found at .venv. Creating..." -ForegroundColor Cyan
    if (Get-Command py -ErrorAction SilentlyContinue) {
        py -m venv .venv
    } elseif (Get-Command python -ErrorAction SilentlyContinue) {
        python -m venv .venv
    } else {
        Write-Error "[dev] Python binary not found in PATH. Please install Python 3.10+."
        exit 1
    }
}

# Ensure dependencies are installed
$VenvPytest = Join-Path $ProjectRoot ".venv\Scripts\pytest.exe"
if (-not (Test-Path $VenvPytest)) {
    Write-Host "[dev] Installing dependencies from requirements.txt..." -ForegroundColor Cyan
    & $VenvPython -m pip install --upgrade pip
    & $VenvPip install -r requirements.txt
}

$env:PYTHONPATH = $ProjectRoot

switch ($Action.ToLower()) {
    "run" {
        Write-Host "[dev] Starting fancycopy application..." -ForegroundColor Green
        & $VenvPython main.py @ExtraArgs
    }
    "test" {
        Write-Host "[dev] Running unit tests with pytest..." -ForegroundColor Green
        & $VenvPython -m pytest tests/ @ExtraArgs
    }
    "build" {
        Write-Host "[dev] Building standalone executable with PyInstaller..." -ForegroundColor Green
        & $VenvPython build.py @ExtraArgs
    }
    "install" {
        Write-Host "[dev] Installing/syncing dependencies..." -ForegroundColor Green
        & $VenvPip install -r requirements.txt
    }
}
