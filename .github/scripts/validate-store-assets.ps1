#requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$ArchivePath,
    [Parameter(Mandatory = $true)][string]$PackagePath,
    [Parameter(Mandatory = $true)][string]$Version
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$zip = [IO.Compression.ZipFile]::OpenRead((Resolve-Path -LiteralPath $ArchivePath).Path)
try {
    $entries = @{}
    foreach ($entry in $zip.Entries) {
        $path = $entry.FullName
        if ($path -cnotmatch '\A[a-zA-Z0-9][a-zA-Z0-9._/-]*\z' -or $path.Contains('\') -or
            @($path.Split('/') | Where-Object { $_ -in @('', '.', '..') }).Count -or $entries.ContainsKey($path)) {
            throw "Unsafe or duplicate bundle path: $path"
        }
        $entries[$path] = $entry
    }
    if (-not $entries.ContainsKey('manifest.json')) { throw 'Bundle manifest is missing.' }
    $reader = New-Object IO.StreamReader($entries['manifest.json'].Open())
    try { $manifest = $reader.ReadToEnd() | ConvertFrom-Json } finally { $reader.Dispose() }
    $root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
    $product = Get-Content (Join-Path $root 'packaging/store/product.json') -Raw | ConvertFrom-Json
    if ($manifest.schemaVersion -ne 1 -or $manifest.productId -cne $product.productId -or
        $manifest.releaseVersion -cne $Version -or $manifest.packageFile -cne [IO.Path]::GetFileName($PackagePath) -or
        $manifest.packageSha256 -ine (Get-FileHash -LiteralPath $PackagePath -Algorithm SHA256).Hash) {
        throw 'Bundle version/product or MSIX binding mismatch.'
    }
    $seen = @{}
    foreach ($file in $manifest.files) {
        if ($file.path -eq 'manifest.json' -or $seen.ContainsKey($file.path) -or -not $entries.ContainsKey($file.path)) {
            throw 'Invalid, duplicate or missing manifest file.'
        }
        $seen[$file.path] = $true
        $entry = $entries[$file.path]
        if ($entry.Length -ne $file.bytes -or $file.sha256 -cnotmatch '\A[0-9a-f]{64}\z') {
            throw "Bundle size/hash declaration mismatch: $($file.path)"
        }
        $stream = $entry.Open()
        $sha = [Security.Cryptography.SHA256]::Create()
        try { $actual = ([BitConverter]::ToString($sha.ComputeHash($stream))).Replace('-', '').ToLowerInvariant() }
        finally { $sha.Dispose(); $stream.Dispose() }
        if ($actual -cne $file.sha256) { throw "Bundle file hash mismatch: $($file.path)" }
    }
    if ($seen.Count -ne $entries.Count - 1) { throw 'Bundle contains unlisted files.' }
    foreach ($path in @('identity.json', 'product.json', 'prepared/upload.json', 'prepared/en-us/assets.json',
        'listing/en-us.json', 'listing/ru-ru.json', 'listing/en-us.md', 'listing/ru-ru.md',
        'privacy/en-us.md', 'privacy/ru-ru.md', 'certification-notes.md')) {
        if (-not $seen.ContainsKey($path)) { throw "Bundle is missing required content: $path" }
    }
    Write-Host "Validated Store assets bundle: $($seen.Count) files bound to the exact MSIX."
} finally { $zip.Dispose() }
