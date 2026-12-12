param(
    [switch]$CreateCleanZip
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$ParentDir = Split-Path -Parent $ProjectRoot
$ZipPath = Join-Path $ParentDir "CHARINGAN-SN-AI-clean.zip"

Get-ChildItem -Path $ProjectRoot -Recurse -Directory -Force -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -in @("__pycache__", ".pytest_cache", "venv", ".venv") } |
    Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

Get-ChildItem -Path $ProjectRoot -Recurse -File -Include "*.pyc", "*.pyo", "*.db", "*.sqlite3" -Force -ErrorAction SilentlyContinue |
    Remove-Item -Force -ErrorAction SilentlyContinue

if ($CreateCleanZip) {
    if (Test-Path $ZipPath) {
        Remove-Item $ZipPath -Force
    }
    Compress-Archive -Path "$ProjectRoot\*" -DestinationPath $ZipPath -Force
    Write-Host "Archive propre créée : $ZipPath"
} else {
    Write-Host "Nettoyage terminé dans : $ProjectRoot"
}
