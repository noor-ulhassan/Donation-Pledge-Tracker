# Builds the app folder, then the setup file. Run it from the project folder:
#   powershell -ExecutionPolicy Bypass -File installer\build.ps1

$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot)

.\.venv\Scripts\pyinstaller.exe --noconfirm --windowed --name DonationPledgeTracker `
    --icon "$PWD\assets\icon.ico" --specpath build `
    --add-data "$PWD\assets:assets" --add-data "$PWD\sample_data:sample_data" app\main.py
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed." }

$compiler = "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe", "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe", "$env:ProgramFiles\Inno Setup 6\ISCC.exe" |
    Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $compiler) { throw "The app folder is ready, but Inno Setup 6 is not installed, so no setup file was made." }

& $compiler installer\setup.iss
if ($LASTEXITCODE -ne 0) { throw "Inno Setup failed." }
