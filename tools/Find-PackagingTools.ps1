[CmdletBinding()]
param([string]$MakeAppxPath, [string]$MakePriPath)

$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$root = Split-Path -Parent $PSScriptRoot

if ($MakeAppxPath) {
    $MakeAppxPath = (Resolve-Path -LiteralPath $MakeAppxPath).Path
    if (-not $MakePriPath) { $MakePriPath = Join-Path (Split-Path $MakeAppxPath -Parent) 'makepri.exe' }
} else {
    $sdk = Join-Path ([Environment]::GetFolderPath('ProgramFilesX86')) 'Windows Kits/10'
    $candidates = @()
    $command = Get-Command makeappx.exe -ErrorAction SilentlyContinue
    if ($command) { $candidates += $command.Source }
    $candidates += @(Get-ChildItem (Join-Path $sdk 'bin/*/x64/makeappx.exe') -ErrorAction SilentlyContinue |
        Sort-Object FullName -Descending | Select-Object -ExpandProperty FullName)
    $cached = Join-Path $root '.tools/windows-sdk'
    if (Test-Path -LiteralPath $cached) {
        $candidates += @(Get-ChildItem $cached -Recurse -Filter makeappx.exe |
            Where-Object { $_.Directory.Name -eq 'x64' } | Select-Object -ExpandProperty FullName)
    }
    foreach ($candidate in $candidates) {
        $pri = if ($MakePriPath) { $MakePriPath } else { Join-Path (Split-Path $candidate -Parent) 'makepri.exe' }
        if (Test-Path -LiteralPath $pri -PathType Leaf) {
            $MakeAppxPath = $candidate
            $MakePriPath = $pri
            break
        }
    }
    if (-not $MakeAppxPath) {
        & dotnet restore (Join-Path $root 'packaging/PackagingTools.csproj') --packages $cached | Out-Host
        if ($LASTEXITCODE -ne 0) { throw 'Could not restore Windows SDK MakeAppx/MakePri tools.' }
        $MakeAppxPath = Get-ChildItem $cached -Recurse -Filter makeappx.exe |
            Where-Object { $_.Directory.Name -eq 'x64' } | Select-Object -First 1 -ExpandProperty FullName
        if ($MakeAppxPath -and -not $MakePriPath) {
            $MakePriPath = Join-Path (Split-Path $MakeAppxPath -Parent) 'makepri.exe'
        }
    }
}
foreach ($path in @($MakeAppxPath, $MakePriPath)) {
    if (-not $path -or -not (Test-Path -LiteralPath $path -PathType Leaf)) {
        throw 'Install Windows SDK MakeAppx and MakePri, or supply both tool paths.'
    }
}
[pscustomobject]@{ MakeAppx = $MakeAppxPath; MakePri = $MakePriPath }
