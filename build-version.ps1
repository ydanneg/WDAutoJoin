[CmdletBinding()]
param([string]$Version)

$ErrorActionPreference = 'Stop'
if ($PSBoundParameters.ContainsKey('Version')) {
    $appVersion = $Version
} elseif (-not [string]::IsNullOrWhiteSpace($env:WARDOGSSLOTSPOT_RELEASE_VERSION)) {
    $appVersion = $env:WARDOGSSLOTSPOT_RELEASE_VERSION
} else {
    [xml]$versionProps = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'Directory.Build.props') -Raw
    $appVersion = $versionProps.SelectSingleNode('/Project/PropertyGroup/Version').InnerText
}
if ($appVersion -cnotmatch '\A(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\z') {
    throw 'Version must be MAJOR.MINOR.PATCH with no leading zeros or suffix.'
}
foreach ($part in $appVersion.Split('.')) {
    $component = 0
    if (-not [int]::TryParse($part, [ref]$component) -or $component -gt 65534) {
        throw 'Version components must not exceed 65534 (assembly version limit).'
    }
}
$msixVersion = "$appVersion.0"
Write-Host "Building version $appVersion (Windows/MSIX $msixVersion)"
