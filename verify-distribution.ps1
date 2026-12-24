[CmdletBinding()]
param([string]$Version, [switch]$Msi)

$ErrorActionPreference = 'Stop'
$versionArguments = @{}
if ($PSBoundParameters.ContainsKey('Version')) { $versionArguments.Version = $Version }
. (Join-Path $PSScriptRoot 'build-version.ps1') @versionArguments
$exe = Join-Path $PSScriptRoot 'publish/win-x64/WardogsSlotSpot.exe'
$info = [Diagnostics.FileVersionInfo]::GetVersionInfo($exe)
$fileVersion = "$($info.FileMajorPart).$($info.FileMinorPart).$($info.FileBuildPart).$($info.FilePrivatePart)"
if ($fileVersion -cne $msixVersion -or $info.ProductVersion -cne $appVersion) {
    throw "Portable executable version mismatch: $fileVersion / $($info.ProductVersion)."
}
$package = Join-Path $PSScriptRoot "publish/msix/WardogsSlotSpot-$msixVersion-x64.msix"
& (Join-Path $PSScriptRoot 'tools/Test-MsixPackage.ps1') -PackagePath $package -ExpectedVersion $msixVersion
if ($Msi) {
    $installer = New-Object -ComObject WindowsInstaller.Installer
    $database = $installer.OpenDatabase((Join-Path $PSScriptRoot 'publish/msi/WardogsSlotSpot.msi'), 0)
    $query = $database.OpenView("SELECT Value FROM Property WHERE Property = 'ProductVersion'")
    try {
        $query.Execute()
        $record = $query.Fetch()
        if (-not $record -or $record.StringData(1) -cne $appVersion) { throw 'MSI ProductVersion mismatch.' }
    } finally {
        $query.Close()
        foreach ($item in @($record, $query, $database, $installer)) {
            if ($null -ne $item) { [Runtime.InteropServices.Marshal]::FinalReleaseComObject($item) | Out-Null }
        }
    }
}
Write-Host "Verified distribution metadata for version $appVersion."
