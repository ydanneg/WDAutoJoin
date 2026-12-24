$ErrorActionPreference = 'Stop'
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$saved = @{}
foreach ($name in @('WARDOGSSLOTSPOT_RELEASE_VERSION', 'GITHUB_REF_TYPE', 'GITHUB_REF_NAME')) {
    $saved[$name] = [Environment]::GetEnvironmentVariable($name)
}
try {
    $env:WARDOGSSLOTSPOT_RELEASE_VERSION = '2.3.4'
    . (Join-Path $root 'build-version.ps1')
    if ($appVersion -cne '2.3.4' -or $msixVersion -cne '2.3.4.0') { throw 'Release override mismatch.' }
    . (Join-Path $root 'build-version.ps1') -Version '3.2.1'
    if ($appVersion -cne '3.2.1') { throw 'Explicit version must take precedence.' }
    foreach ($invalid in @('', 'v1.2.3', '1.02.3', '1.2.3-beta', '1.2', '65535.0.0', '1.2.3.4', '999999999999999999.0.0', '1.2.3;echo bad')) {
        $rejected = $false
        try { . (Join-Path $root 'build-version.ps1') -Version $invalid } catch { $rejected = $true }
        if (-not $rejected) { throw "Invalid version was accepted: $invalid" }
    }
    . (Join-Path $root 'build-version.ps1') -Version '0.1.1'
    if ($appVersion -cne '0.1.1') { throw 'Legacy portable/MSI versions must remain buildable.' }
    $env:WARDOGSSLOTSPOT_RELEASE_VERSION = $null
    $env:GITHUB_REF_TYPE = 'tag'
    $env:GITHUB_REF_NAME = 'v9.8.7'
    . (Join-Path $root 'build-version.ps1')
    [xml]$props = Get-Content (Join-Path $root 'Directory.Build.props') -Raw
    if ($appVersion -cne $props.SelectSingleNode('/Project/PropertyGroup/Version').InnerText) {
        throw 'A Git tag must not override the local default.'
    }
    Write-Host 'Version precedence, legacy versions, tag independence and malformed-input checks passed.'
} finally {
    foreach ($name in $saved.Keys) { [Environment]::SetEnvironmentVariable($name, $saved[$name]) }
}
