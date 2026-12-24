# Compatibility entry point for the original four-part MSIX build command.
param([Parameter(Mandatory = $true)][string]$Version, [string]$IdentityPath, [switch]$Development, [string]$MakeAppxPath, [string]$MakePriPath)
$ErrorActionPreference = 'Stop'
if ($Version -cnotmatch '\A(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.0\z') {
    throw 'Use a four-part Store version such as 1.0.0.0; the final component must be zero.'
}
$root = Split-Path -Parent $PSScriptRoot
$arguments = @{ Version = $Version.Substring(0, $Version.Length - 2); Development = [bool]$Development }
foreach ($name in @('IdentityPath', 'MakeAppxPath', 'MakePriPath')) {
    if ($PSBoundParameters.ContainsKey($name)) { $arguments[$name] = $PSBoundParameters[$name] }
}
& (Join-Path $root 'build-msix.ps1') @arguments
$suffix = if ($Development) { '-development' } else { '' }
$filename = "WardogsSlotSpot-$Version-x64$suffix.msix"
$dist = Join-Path $root 'dist/store'
New-Item -ItemType Directory -Force -Path $dist | Out-Null
foreach ($name in @($filename, ($filename + '.json'))) {
    Copy-Item -LiteralPath (Join-Path $root "publish/msix/$name") -Destination $dist -Force
}