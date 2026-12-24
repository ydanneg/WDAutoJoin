[CmdletBinding()]
param(
    [ValidateSet('Debug', 'Release')][string]$Configuration = 'Release',
    [string]$Version,
    [switch]$Msi
)

$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$versionArguments = @{}
if ($PSBoundParameters.ContainsKey('Version')) { $versionArguments.Version = $Version }
. (Join-Path $PSScriptRoot 'build-version.ps1') @versionArguments
if ($Msi) {
    $parts = $appVersion.Split('.')
    if ([int]$parts[0] -gt 255 -or [int]$parts[1] -gt 255) {
        throw 'MSI major and minor versions must not exceed 255.'
    }
    $wix = Get-Command wix -ErrorAction SilentlyContinue
    $localWix = Join-Path $PSScriptRoot '.tools/wix/wix.exe'
    if (-not $wix -and (Test-Path -LiteralPath $localWix -PathType Leaf)) {
        $wix = [pscustomobject]@{ Source = $localWix }
    }
    if (-not $wix) { throw 'Install WiX 6.0.2 and WixToolset.UI.wixext/6.0.2 to build the MSI.' }
}

$stage = Join-Path $PSScriptRoot ('publish/portable-stage/' + [guid]::NewGuid().ToString('N'))
$output = Join-Path $PSScriptRoot 'publish/win-x64'
$project = Join-Path $PSScriptRoot 'src/WardogsSlotSpot/WardogsSlotSpot.csproj'
$publishArguments = @(
    'publish', $project, '-c', $Configuration, '-r', 'win-x64', '--self-contained',
    '-o', $stage, '-p:PublishSingleFile=true', '-p:IncludeNativeLibrariesForSelfExtract=true',
    '-p:EnableCompressionInSingleFile=true', '-p:DebugType=embedded',
    "-p:Version=$appVersion"
)
& dotnet @publishArguments
if ($LASTEXITCODE -ne 0) { throw 'Portable dotnet publish failed.' }
New-Item -ItemType Directory -Force -Path $output | Out-Null
$exe = Join-Path $output 'WardogsSlotSpot.exe'
Copy-Item -LiteralPath (Join-Path $stage 'WardogsSlotSpot.exe') -Destination $exe -Force

if ($Msi) {
    $msiOutput = Join-Path $PSScriptRoot 'publish/msi'
    New-Item -ItemType Directory -Force -Path $msiOutput | Out-Null
    $wixArguments = @(
        'build', '-arch', 'x64', '-pdbtype', 'none', '-ext', 'WixToolset.UI.wixext/6.0.2',
        '-d', "Version=$appVersion", '-d', "Executable=$exe",
        '-o', (Join-Path $msiOutput 'WardogsSlotSpot.msi'),
        (Join-Path $PSScriptRoot 'installer/WardogsSlotSpot.wxs'),
        (Join-Path $PSScriptRoot 'installer/setup-ui.wxs')
    )
    & $wix.Source @wixArguments
    if ($LASTEXITCODE -ne 0) { throw 'WiX build failed.' }
}
Write-Host "Portable executable created: $exe"
