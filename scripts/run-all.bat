@echo off
setlocal ENABLEDELAYEDEXPANSION

REM Single point runner (Windows). Spawns Python services and runs Blazor UI.

set SCRIPT_DIR=%~dp0
set REPO_ROOT=%SCRIPT_DIR%..

powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%run-all.ps1" %*

endlocal
