param(
    [string]$Tag,
    [switch]$Msi
)

$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$root = Split-Path -Parent $PSScriptRoot
$pattern = '\Av?(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\z'

function Get-ExactGitTag {
    # Windows PowerShell 5.1 treats redirected native stderr as an error.
    $ErrorActionPreference = 'SilentlyContinue'
    $candidate = & git -C $root describe --tags --exact-match 2>$null
    if ($LASTEXITCODE -eq 0) {
        $candidate
    }
}

if (-not $PSBoundParameters.ContainsKey('Tag')) {
    $Tag = '0.0.0'
    if (Get-Command git -ErrorAction SilentlyContinue) {
        $localTag = Get-ExactGitTag
        if ($localTag -cmatch $pattern) {
            $Tag = $localTag
        }
    }
}
if ($Tag -cnotmatch $pattern) {
    throw 'Expected a version tag such as v0.0.1'
}
$parts = @($Matches[1], $Matches[2], $Matches[3])
$limits = if ($Msi) { @(255, 255, 65535) } else { @(65535, 65535, 65535) }
for ($i = 0; $i -lt $parts.Count; $i++) {
    $component = 0
    if (-not [int]::TryParse($parts[$i], [ref]$component) -or $component -gt $limits[$i]) {
        throw "Version components must not exceed $($limits -join '.')"
    }
}
$version = $parts -join '.'

if ($Msi) {
    $wix = Get-Command wix -ErrorAction SilentlyContinue
    if (-not $wix) {
        throw 'Install WiX and add wix to PATH to build the MSI'
    }
}

$publish = Join-Path $root 'build/publish'
$dist = Join-Path $root 'dist'
$project = Join-Path $root 'src/WarDogsSlotSpot/WarDogsSlotSpot.csproj'
dotnet publish $project -c Release -r win-x64 --self-contained -o $publish `
    -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true -p:DebugType=embedded `
    "-p:Version=$version" "-p:FileVersion=$version" "-p:InformationalVersion=$version" `
    -p:IncludeSourceRevisionInInformationalVersion=false
if ($LASTEXITCODE -ne 0) {
    throw 'dotnet publish failed'
}
New-Item -ItemType Directory -Force -Path $dist | Out-Null
$exe = Join-Path $dist 'WarDogsSlotSpot.exe'
Copy-Item -LiteralPath (Join-Path $publish 'WarDogsSlotSpot.exe') -Destination $exe -Force

if ($Msi) {
    & $wix.Source build -arch x64 -pdbtype none -ext WixToolset.UI.wixext/6.0.2 `
        -d "Version=$version" -d "Executable=$exe" -o (Join-Path $dist 'WarDogsSlotSpot.msi') `
        (Join-Path $root 'installer/WarDogsSlotSpot.wxs') (Join-Path $root 'installer/setup-ui.wxs')
    if ($LASTEXITCODE -ne 0) {
        throw 'WiX build failed'
    }
}
