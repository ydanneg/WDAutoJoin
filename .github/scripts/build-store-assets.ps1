#requires -Version 5.1
[CmdletBinding()]
param([string]$Version, [string]$PackagePath)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$arguments = @{}
if ($PSBoundParameters.ContainsKey('Version')) { $arguments.Version = $Version }
. (Join-Path $root 'build-version.ps1') @arguments
if (-not $PackagePath) { $PackagePath = Join-Path $root "publish/msix/WardogsSlotSpot-$msixVersion-x64.msix" }
& (Join-Path $root 'tools/Test-MsixPackage.ps1') -PackagePath $PackagePath -ExpectedVersion $msixVersion

$product = Get-Content (Join-Path $root 'packaging/store/product.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$prepared = Join-Path $root 'packaging/store/assets/prepared'
$selection = Get-Content (Join-Path $prepared 'upload.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$inventory = Get-Content (Join-Path $prepared 'en-us/assets.json') -Raw -Encoding UTF8 | ConvertFrom-Json
if ($selection.productId -cne $product.productId -or $selection.language -cne 'en-us' -or
    $inventory.language -cne 'en-us') { throw 'Store artwork metadata mismatch.' }

$sources = [ordered]@{
    'product.json' = Join-Path $root 'packaging/store/product.json'
    'identity.json' = Join-Path $root 'packaging/store/identity.json'
    'prepared/upload.json' = Join-Path $prepared 'upload.json'
    'prepared/en-us/assets.json' = Join-Path $prepared 'en-us/assets.json'
    'privacy/en-us.md' = Join-Path $root 'packaging/store/privacy-policy.md'
    'privacy/ru-ru.md' = Join-Path $root 'packaging/store/privacy/ru-ru.md'
    'certification-notes.md' = Join-Path $root 'packaging/store/certification-notes.md'
}
foreach ($locale in @('en-us', 'ru-ru')) {
    $listingPath = Join-Path $root "packaging/store/listing/$locale.json"
    $listing = Get-Content -LiteralPath $listingPath -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($listing.productId -cne $product.productId -or $listing.language -cne $locale -or
        $listing.features -isnot [array] -or $listing.features.Count -gt 20 -or
        @($listing.features | Where-Object { $_ -isnot [string] -or [string]::IsNullOrWhiteSpace($_) -or $_.Length -gt 200 }).Count) {
        throw "Invalid listing features for $locale."
    }
    $sources["listing/$locale.json"] = $listingPath
    $sources["listing/$locale.md"] = Join-Path $root "packaging/store/listing-$locale.md"
}
foreach ($asset in $inventory.assets) {
    if ($asset.file -cnotmatch '\A[a-zA-Z0-9][a-zA-Z0-9._-]*\.png\z') { throw 'Unsafe inventoried image filename.' }
    $key = "prepared/en-us/$($asset.file)"
    if ($sources.Contains($key)) { throw 'Duplicate inventoried image.' }
    $path = Join-Path $prepared "en-us/$($asset.file)"
    if ((Get-Item -LiteralPath $path).Length -ne $asset.bytes -or
        (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ine $asset.sha256) {
        throw "Inventory hash/size mismatch: $($asset.file)"
    }
    $sources[$key] = $path
}
foreach ($image in $selection.images) {
    if ($image.file -cnotmatch '\A[a-zA-Z0-9][a-zA-Z0-9._-]*\.png\z' -or
        -not $sources.Contains("prepared/en-us/$($image.file)")) { throw 'Selected artwork is missing from inventory.' }
}
$stage = Join-Path $root ('.tools/store-assets/' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $stage | Out-Null
$files = @()
foreach ($relative in $sources.Keys) {
    $destination = Join-Path $stage $relative
    New-Item -ItemType Directory -Force -Path (Split-Path $destination -Parent) | Out-Null
    Copy-Item -LiteralPath $sources[$relative] -Destination $destination
    if ((Get-Item -LiteralPath $destination).Length -eq 0) { throw "Empty bundle source: $relative" }
    $files += [ordered]@{
        path = $relative
        bytes = (Get-Item -LiteralPath $destination).Length
        sha256 = (Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash.ToLowerInvariant()
    }
}
$manifest = [ordered]@{
    schemaVersion = 1
    productId = $product.productId
    releaseVersion = $appVersion
    packageFile = [IO.Path]::GetFileName($PackagePath)
    packageSha256 = (Get-FileHash -LiteralPath $PackagePath -Algorithm SHA256).Hash.ToLowerInvariant()
    languages = @('en-us', 'ru-ru')
    artworkLanguages = @('en-us')
    files = $files
}
$utf8 = New-Object Text.UTF8Encoding($false)
[IO.File]::WriteAllText((Join-Path $stage 'manifest.json'), ($manifest | ConvertTo-Json -Depth 10), $utf8)
$output = Join-Path $root 'publish/store-assets'
New-Item -ItemType Directory -Force -Path $output | Out-Null
$archive = Join-Path $output "WardogsSlotSpot-$appVersion-store-assets.zip"
$temporary = Join-Path $stage 'bundle.zip'
$zip = [IO.Compression.ZipFile]::Open($temporary, [IO.Compression.ZipArchiveMode]::Create)
try {
    foreach ($relative in @('manifest.json') + @($sources.Keys)) {
        [IO.Compression.ZipFileExtensions]::CreateEntryFromFile($zip, (Join-Path $stage $relative), $relative) | Out-Null
    }
} finally { $zip.Dispose() }
Copy-Item -LiteralPath $temporary -Destination $archive -Force
& (Join-Path $PSScriptRoot 'validate-store-assets.ps1') -ArchivePath $archive -PackagePath $PackagePath -Version $appVersion
Write-Host "Created Store assets bundle: $archive"
