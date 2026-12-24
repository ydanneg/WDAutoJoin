[CmdletBinding()]
param(
    [string]$Version,
    [string]$IdentityPath,
    [switch]$Development,
    [string]$MakeAppxPath,
    [string]$MakePriPath
)

$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$versionArguments = @{}
if ($PSBoundParameters.ContainsKey('Version')) { $versionArguments.Version = $Version }
. (Join-Path $PSScriptRoot 'build-version.ps1') @versionArguments
if (([version]$appVersion).Major -eq 0) { throw 'The first Store version component must be at least 1.' }
if ($Development) {
    if ($IdentityPath) { throw 'Choose either -Development or -IdentityPath.' }
    $identity = [pscustomobject]@{
        Name = 'WardogsSlotSpot.Development'
        Publisher = 'CN=WardogsSlotSpot Development'
        PublisherDisplayName = 'WardogsSlotSpot Development'
    }
} else {
    if (-not $IdentityPath) { $IdentityPath = Join-Path $PSScriptRoot 'packaging/store/identity.json' }
    $identity = Get-Content -LiteralPath $IdentityPath -Raw -Encoding UTF8 | ConvertFrom-Json
    foreach ($field in @('Name', 'Publisher', 'PublisherDisplayName')) {
        if ([string]::IsNullOrWhiteSpace($identity.$field) -or $identity.$field -match 'REPLACE_') {
            throw "Replace $field with the exact Partner Center value."
        }
    }
    if ($identity.Name -eq 'WardogsSlotSpot.Development') { throw 'Use -Development for the test identity.' }
}
if ($identity.Name -cnotmatch '\A[A-Za-z0-9.-]{3,50}\z' -or $identity.Publisher -notmatch '^CN=') {
    throw 'Invalid package identity Name or Publisher.'
}
$tools = & (Join-Path $PSScriptRoot 'tools/Find-PackagingTools.ps1') -MakeAppxPath $MakeAppxPath -MakePriPath $MakePriPath
$stage = Join-Path $PSScriptRoot ('publish/msix-stage/' + [guid]::NewGuid().ToString('N'))
$output = Join-Path $PSScriptRoot 'publish/msix'
$project = Join-Path $PSScriptRoot 'src/WardogsSlotSpot/WardogsSlotSpot.csproj'
$publishArguments = @(
    'publish', $project, '-c', 'Release', '-r', 'win-x64', '--self-contained',
    '-o', $stage, '-p:StoreBuild=true', '-p:PublishSingleFile=false',
    '-p:PublishTrimmed=false', '-p:DebugType=embedded', "-p:Version=$appVersion"
)
& dotnet @publishArguments
if ($LASTEXITCODE -ne 0) { throw 'Store dotnet publish failed.' }
[xml]$manifest = Get-Content (Join-Path $PSScriptRoot 'packaging/AppxManifest.xml') -Raw
$manifest.Package.Identity.Name = $identity.Name
$manifest.Package.Identity.Publisher = $identity.Publisher
$manifest.Package.Identity.Version = $msixVersion
$manifest.Package.Properties.PublisherDisplayName = $identity.PublisherDisplayName
$manifestPath = Join-Path $stage 'AppxManifest.xml'
$manifest.Save($manifestPath)

Add-Type -AssemblyName System.Drawing
$assets = Join-Path $stage 'Assets'
New-Item -ItemType Directory -Force -Path $assets, $output | Out-Null
$iconPath = Join-Path $PSScriptRoot 'src/WardogsSlotSpot/Icons/App.ico'
$images = @(@('StoreLogo', 50), @('Square44x44Logo', 44), @('Square150x150Logo', 150))
foreach ($size in @(16,20,24,30,32,36,40,48,60,64,72,80,96,256)) {
    foreach ($form in @('', '_altform-unplated', '_altform-lightunplated')) {
        $images += ,@("Square44x44Logo.targetsize-$size$form", $size)
    }
}
foreach ($item in $images) {
    $size = [int]$item[1]
    $icon = New-Object System.Drawing.Icon($iconPath, $size, $size)
    $bitmap = New-Object System.Drawing.Bitmap($size, $size)
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    try {
        $graphics.DrawIcon($icon, (New-Object System.Drawing.Rectangle(0, 0, $size, $size)))
        $bitmap.Save((Join-Path $assets ($item[0] + '.png')), [System.Drawing.Imaging.ImageFormat]::Png)
    } finally {
        $graphics.Dispose()
        $bitmap.Dispose()
        $icon.Dispose()
    }
}
# Index shell icon qualifiers; otherwise Windows cannot select unplated variants.
# Give MakePri only shell assets, keeping bundled .NET language DLLs out of PRI.
$priRoot = "$stage.pri-input"
New-Item -ItemType Directory -Force -Path (Join-Path $priRoot 'Assets') | Out-Null
Get-ChildItem -LiteralPath $assets -Filter '*.png' | Copy-Item -Destination (Join-Path $priRoot 'Assets')
$priConfig = "$stage.priconfig.xml"
& $tools.MakePri createconfig /cf $priConfig /dq en-US /pv 10.0.0 /o *> "$stage.makepri-config.log"
if ($LASTEXITCODE -ne 0) { throw 'MakePri configuration failed.' }
[xml]$config = Get-Content -LiteralPath $priConfig -Raw
foreach ($node in @($config.SelectNodes('//packaging'))) { $node.ParentNode.RemoveChild($node) | Out-Null }
$config.Save($priConfig)
& $tools.MakePri new /pr $priRoot /cf $priConfig /mn $manifestPath /of (Join-Path $stage 'resources.pri') /o *> "$stage.makepri.log"
if ($LASTEXITCODE -ne 0) { throw 'MakePri resource indexing failed.' }
$suffix = if ($Development) { '-development' } else { '' }
$package = Join-Path $output "WardogsSlotSpot-$msixVersion-x64$suffix.msix"
$log = "$stage.makeappx.log"
& $tools.MakeAppx pack /d $stage /p $package /h SHA256 /o *> $log
if ($LASTEXITCODE -ne 0) {
    Get-Content -LiteralPath $log -Tail 30 | Write-Host
    throw "MakeAppx failed; see $log"
}
& (Join-Path $PSScriptRoot 'tools/Test-MsixPackage.ps1') -PackagePath $package -ExpectedVersion $msixVersion -ExpectedIdentity $identity
$summary = [ordered]@{
    Version = $msixVersion
    Development = [bool]$Development
    Identity = $identity
    Architecture = 'x64'
    Signed = $false
    Package = Split-Path $package -Leaf
    SHA256 = (Get-FileHash -LiteralPath $package -Algorithm SHA256).Hash
    StagingDirectory = $stage
}
$summary | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath ($package + '.json') -Encoding UTF8
Write-Host "Created unsigned MSIX: $package"
if ($Development) { Write-Host 'Development identity: do not upload this package to Partner Center.' }
