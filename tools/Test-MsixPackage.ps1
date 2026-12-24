[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$PackagePath,
    [string]$ExpectedVersion,
    [object]$ExpectedIdentity
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression.FileSystem
Add-Type -AssemblyName System.Drawing
$archive = [System.IO.Compression.ZipFile]::OpenRead((Resolve-Path -LiteralPath $PackagePath).Path)
try {
    $entry = $archive.GetEntry('AppxManifest.xml')
    if (-not $entry) { throw 'MSIX manifest is missing.' }
    $reader = New-Object System.IO.StreamReader($entry.Open())
    try { [xml]$manifest = $reader.ReadToEnd() } finally { $reader.Dispose() }
    if (-not $ExpectedIdentity) {
        $ExpectedIdentity = Get-Content (Join-Path $PSScriptRoot '../packaging/store/identity.json') -Raw | ConvertFrom-Json
    }
    $identity = $manifest.Package.Identity
    if ($identity.Name -cne $ExpectedIdentity.Name -or $identity.Publisher -cne $ExpectedIdentity.Publisher -or
        $manifest.Package.Properties.PublisherDisplayName -cne $ExpectedIdentity.PublisherDisplayName -or
        $identity.ProcessorArchitecture -cne 'x64' -or ($ExpectedVersion -and $identity.Version -cne $ExpectedVersion)) {
        throw 'MSIX identity, architecture or version does not match the requested build.'
    }
    $ns = New-Object System.Xml.XmlNamespaceManager($manifest.NameTable)
    $ns.AddNamespace('f', 'http://schemas.microsoft.com/appx/manifest/foundation/windows10')
    $ns.AddNamespace('d', 'http://schemas.microsoft.com/appx/manifest/desktop/windows10')
    $ns.AddNamespace('r', 'http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities')
    $task = $manifest.SelectSingleNode('//d:StartupTask', $ns)
    if (-not $task -or $task.TaskId -cne 'WardogsSlotSpotStartup' -or $task.Enabled -cne 'false') {
        throw 'The packaged startup task must match the app and be opt-in.'
    }
    if (-not $manifest.SelectSingleNode('//r:Capability[@Name="runFullTrust"]', $ns)) {
        throw 'The desktop app requires runFullTrust.'
    }
    foreach ($name in @('WardogsSlotSpot.exe', 'WardogsSlotSpot.dll', 'coreclr.dll',
        'hostfxr.dll', 'System.Windows.Forms.dll', 'WinRT.Runtime.dll',
        'AppxBlockMap.xml', '[Content_Types].xml', 'resources.pri')) {
        if (-not $archive.GetEntry($name)) { throw "Missing package payload: $name" }
    }
    $images = @(
        @{ Name = 'StoreLogo'; Size = 50 },
        @{ Name = 'Square44x44Logo'; Size = 44 },
        @{ Name = 'Square150x150Logo'; Size = 150 }
    )
    foreach ($size in @(16,20,24,30,32,36,40,48,60,64,72,80,96,256)) {
        foreach ($form in @('', '_altform-unplated', '_altform-lightunplated')) {
            $images += @{ Name = "Square44x44Logo.targetsize-$size$form"; Size = $size }
        }
    }
    foreach ($asset in $images) {
        $entry = $archive.GetEntry('Assets/' + $asset.Name + '.png')
        if (-not $entry) { throw "Missing package logo: $($asset.Name)" }
        $stream = $entry.Open()
        $bitmap = $null
        try {
            $bitmap = [System.Drawing.Image]::FromStream($stream)
            if ($bitmap.Width -ne $asset.Size -or $bitmap.Height -ne $asset.Size -or
                $bitmap.RawFormat.Guid -ne [System.Drawing.Imaging.ImageFormat]::Png.Guid) {
                throw "Invalid dimensions or format: $($asset.Name)"
            }
        } finally {
            if ($bitmap) { $bitmap.Dispose() }
            $stream.Dispose()
        }
    }
    $temporary = Join-Path $PSScriptRoot ('../.tools/package-verification/' + [guid]::NewGuid().ToString('N') + '.exe')
    New-Item -ItemType Directory -Force -Path (Split-Path $temporary -Parent) | Out-Null
    try {
        [IO.Compression.ZipFileExtensions]::ExtractToFile($archive.GetEntry('WardogsSlotSpot.exe'), $temporary)
        $info = [Diagnostics.FileVersionInfo]::GetVersionInfo($temporary)
        $fileVersion = "$($info.FileMajorPart).$($info.FileMinorPart).$($info.FileBuildPart).$($info.FilePrivatePart)"
        if ($fileVersion -cne $identity.Version) { throw 'Packaged executable and manifest versions differ.' }
    } finally {
        if (Test-Path -LiteralPath $temporary) { Remove-Item -LiteralPath $temporary -Force }
    }
    Write-Host 'Verified MSIX identity/version, runtime, startup, PRI and all 45 PNG resources.'
} finally {
    $archive.Dispose()
}
