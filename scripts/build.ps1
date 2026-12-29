<#
.SYNOPSIS
    Build the firmware for one keyboard inside Docker. Nothing else is installed on your PC.
.EXAMPLE
    powershell -ExecutionPolicy Bypass -File scripts\build.ps1 v1max    # Keychron V1 Max (QMK + Vial) -> .bin
    powershell -ExecutionPolicy Bypass -File scripts\build.ps1 b1pro    # Keychron B1 Pro (ZMK)        -> .uf2
.NOTES
    The finished file and its SHA-256 checksum are written to build_output\.
    Step-by-step instructions for beginners: BUILDING.md
#>
param([Parameter(Position = 0)][string]$Board)
$ErrorActionPreference = 'Stop'

function Stop-Build($message) { Write-Host "ERROR: $message" -ForegroundColor Red; exit 1 }

$root = Split-Path -Parent $PSScriptRoot
switch ($Board) {
    'v1max' {
        $image = 'ubuntu:24.04'
        $keymap = Get-Content (Join-Path $root 'firmware\qmk\v1_max_ansi_encoder\vial8\keymap.c') -Raw
        if ($keymap -notmatch '#define VIAL8_VERSION "([^"]+)"') { Stop-Build 'could not read the V1 Max version from keymap.c' }
        $version = $Matches[1]
        $name = "keychron_v1_max_ansi_encoder_vial8-v$version.bin"
    }
    'b1pro' {
        $image = 'zmkfirmware/zmk-build-arm:3.2'
        $version = (Get-Content (Join-Path $root 'firmware\zmk\b1_pro\VERSION') -Raw).Trim()
        $name = "keychron_b1_pro_zmk-v$version.uf2"
    }
    default { Stop-Build 'say which keyboard to build:  scripts\build.ps1 v1max   or   scripts\build.ps1 b1pro' }
}

if (-not (Get-Command docker -ErrorAction SilentlyContinue)) { Stop-Build 'Docker is not installed. See BUILDING.md, step 2.' }
docker info *> $null
if ($LASTEXITCODE -ne 0) { Stop-Build 'Docker is installed but not running. Start Docker Desktop, wait until it says the engine is running, then run this command again.' }

$out = Join-Path $root 'build_output'
New-Item -ItemType Directory -Force $out | Out-Null

Write-Host "Building $Board v$version in Docker ($image). The first build downloads a few hundred MB and takes 5 to 20 minutes."
docker run --rm -v "${root}:/repo:ro" -v "${out}:/out" $image bash "/repo/scripts/ci/build-$Board.sh" $version /out
if ($LASTEXITCODE -ne 0) { Stop-Build 'the build failed. Read the messages above for the first error.' }

$file = Join-Path $out $name
if (-not (Test-Path $file)) { Stop-Build "the build finished but $file was not created." }
$sha = [System.Security.Cryptography.SHA256]::Create()
$hash = -join ($sha.ComputeHash([System.IO.File]::ReadAllBytes($file)) | ForEach-Object { $_.ToString('x2') })
"$hash  $name" | Set-Content -Encoding ascii "$file.sha256"
Write-Host "$hash  $name"
Write-Host "`nDone. Your firmware is: build_output\$name" -ForegroundColor Green
