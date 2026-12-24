<#
.SYNOPSIS
Signs a separate local-test MSIX copy with a new non-exportable certificate.
.DESCRIPTION
Does not trust certificates or install packages. Private keys remain in the
current user's Windows certificate store. Use -WhatIf to validate inputs only.
#>
[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [Parameter(Mandatory = $true)][string] $PackagePath,
    [string] $SignToolPath,
    [string] $OutputDirectory,
    [ValidateRange(1, 90)][int] $ValidDays = 14
)
$ErrorActionPreference = 'Stop'
if (!$OutputDirectory) { $OutputDirectory = Join-Path $PSScriptRoot '..\.tools\development-signing' }
$source = (Resolve-Path -LiteralPath $PackagePath).Path
if ([IO.Path]::GetExtension($source) -ne '.msix') { throw 'PackagePath must be an MSIX file.' }
if (!$SignToolPath) {
    $command = Get-Command signtool.exe -ErrorAction SilentlyContinue
    if ($command) { $SignToolPath = $command.Source }
    else {
        $sdkBin = Join-Path ${env:ProgramFiles(x86)} 'Windows Kits\10\bin'
        $SignToolPath = Get-ChildItem "$sdkBin\*\x64\signtool.exe" -ErrorAction SilentlyContinue |
            Sort-Object FullName -Descending | Select-Object -First 1 -ExpandProperty FullName
    }
}
if (!$SignToolPath -or !(Test-Path -LiteralPath $SignToolPath -PathType Leaf)) {
    throw 'Install Windows SDK SignTool, or pass -SignToolPath.'
}
$SignToolPath = (Resolve-Path -LiteralPath $SignToolPath).Path
Add-Type -AssemblyName System.IO.Compression.FileSystem
$archive = [IO.Compression.ZipFile]::OpenRead($source)
try {
    if ($archive.GetEntry('AppxSignature.p7x')) { throw 'Input is already signed; use the unsigned build output.' }
    $entry = $archive.GetEntry('AppxManifest.xml')
    if (!$entry) { throw 'Package has no AppxManifest.xml.' }
    $reader = [IO.StreamReader]::new($entry.Open())
    try {
        $settings = [Xml.XmlReaderSettings]::new()
        $settings.DtdProcessing = [Xml.DtdProcessing]::Prohibit
        $settings.XmlResolver = $null
        $xmlReader = [Xml.XmlReader]::Create($reader, $settings)
        try {
            $manifest = [Xml.XmlDocument]::new()
            $manifest.XmlResolver = $null
            $manifest.Load($xmlReader)
        } finally { $xmlReader.Dispose() }
    } finally { $reader.Dispose() }
    $publisher = [string]$manifest.Package.Identity.Publisher
    if ([string]::IsNullOrWhiteSpace($publisher)) { throw 'Package identity has no publisher.' }
} finally { $archive.Dispose() }
$sourceHash = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
$work = Join-Path ([IO.Path]::GetFullPath($OutputDirectory)) ([Guid]::NewGuid().ToString('N'))
if (!$PSCmdlet.ShouldProcess($source, "Create a $ValidDays-day non-exportable signing certificate for $publisher and sign a copy in $work")) { return }
New-Item -ItemType Directory -Path $work | Out-Null
$certificate = $null
$completed = $false
try {
    $certificate = New-SelfSignedCertificate -Subject $publisher -Type CodeSigningCert -KeyAlgorithm RSA -KeyLength 2048 -HashAlgorithm SHA256 -CertStoreLocation Cert:\CurrentUser\My -KeyExportPolicy NonExportable -NotAfter (Get-Date).AddDays($ValidDays) -FriendlyName 'WardogsSlotSpot local development signing'
    $publicCertificate = Join-Path $work 'development.cer'
    Export-Certificate -Cert $certificate -FilePath $publicCertificate | Out-Null
    $signed = Join-Path $work (([IO.Path]::GetFileNameWithoutExtension($source)) + '-dev.msix')
    Copy-Item -LiteralPath $source -Destination $signed
    & $SignToolPath sign /fd SHA256 /sha1 $certificate.Thumbprint /s My $signed
    if ($LASTEXITCODE -ne 0) { throw "Development signing failed: $LASTEXITCODE" }
    $signature = Get-AuthenticodeSignature -LiteralPath $signed
    # An untrusted self-signed certificate need not have Status=Valid yet.
    if (!$signature.SignerCertificate -or $signature.SignerCertificate.Thumbprint -ne $certificate.Thumbprint) {
        throw 'Signed package does not report the expected signer.'
    }
    if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash -ne $sourceHash) { throw 'Unsigned source package changed.' }
    $state = [ordered]@{
        Thumbprint = $certificate.Thumbprint
        Subject = $certificate.Subject
        Expires = $certificate.NotAfter.ToString('o')
        SignedPackage = $signed
        PublicCertificate = $publicCertificate
        UnsignedPackage = $source
        UnsignedSha256 = $sourceHash
    }
    $state | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $work 'state.json') -Encoding UTF8
    $completed = $true
    [pscustomobject]$state
} finally {
    if (!$completed -and $certificate) {
        Remove-Item -LiteralPath "Cert:\CurrentUser\My\$($certificate.Thumbprint)" -DeleteKey
    }
}
