$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
. (Join-Path $root 'build-version.ps1')
$package = Join-Path $root "publish/msix/WardogsSlotSpot-$msixVersion-x64.msix"
$bundle = Join-Path $root "publish/store-assets/WardogsSlotSpot-$appVersion-store-assets.zip"
$validator = Join-Path $PSScriptRoot 'validate-store-assets.ps1'
& $validator -ArchivePath $bundle -PackagePath $package -Version $appVersion
$work = Join-Path $root ('.tools/store-assets-tests/' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $work | Out-Null
$originalHash = (Get-FileHash -LiteralPath $bundle -Algorithm SHA256).Hash

function Assert-Rejected([scriptblock]$Action, [string]$Case) {
    $rejected = $false
    try { & $Action } catch { $rejected = $true }
    if (-not $rejected) { throw "Bundle guard failed: $Case" }
    Write-Host "Rejected as expected: $Case"
}

Assert-Rejected {
    & $validator -ArchivePath $bundle -PackagePath $package -Version '999.0.0'
} 'wrong release version'
$otherPackage = Join-Path $work ([IO.Path]::GetFileName($package))
[IO.File]::WriteAllText($otherPackage, 'different package bytes')
Assert-Rejected {
    & $validator -ArchivePath $bundle -PackagePath $otherPackage -Version $appVersion
} 'different MSIX bytes'

foreach ($case in @('tampered-file', 'missing-file', 'extra-file', 'duplicate-path', 'parent-path')) {
    $copy = Join-Path $work "$case.zip"
    Copy-Item -LiteralPath $bundle -Destination $copy
    $zip = [IO.Compression.ZipFile]::Open($copy, [IO.Compression.ZipArchiveMode]::Update)
    try {
        switch ($case) {
            'tampered-file' {
                $zip.GetEntry('listing/en-us.json').Delete()
                $entry = $zip.CreateEntry('listing/en-us.json')
                $writer = New-Object IO.StreamWriter($entry.Open())
                try { $writer.Write('tampered') } finally { $writer.Dispose() }
            }
            'missing-file' { $zip.GetEntry('privacy/en-us.md').Delete() }
            'extra-file' { $zip.CreateEntry('unexpected.txt') | Out-Null }
            'duplicate-path' { $zip.CreateEntry('product.json') | Out-Null }
            'parent-path' { $zip.CreateEntry('../outside.txt') | Out-Null }
        }
    } finally { $zip.Dispose() }
    Assert-Rejected {
        & $validator -ArchivePath $copy -PackagePath $package -Version $appVersion
    } $case
}
if ((Get-FileHash -LiteralPath $bundle -Algorithm SHA256).Hash -cne $originalHash) {
    throw 'Regression tests modified the original release bundle.'
}
Write-Host 'Store bundle binding, integrity, inventory and unsafe-path guards passed.'
