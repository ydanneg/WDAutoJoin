# Compatibility entry point; canonical builds live at the repository root.
param([string]$Tag, [switch]$Msi)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$arguments = @{ Msi = [bool]$Msi }
if ($PSBoundParameters.ContainsKey('Tag')) { $arguments.Version = $Tag -creplace '^v', '' }
& (Join-Path $root 'build.ps1') @arguments
$dist = Join-Path $root 'dist'
New-Item -ItemType Directory -Force -Path $dist | Out-Null
Copy-Item -LiteralPath (Join-Path $root 'publish/win-x64/WardogsSlotSpot.exe') -Destination $dist -Force
if ($Msi) { Copy-Item -LiteralPath (Join-Path $root 'publish/msi/WardogsSlotSpot.msi') -Destination $dist -Force }