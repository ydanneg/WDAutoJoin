# Compatibility entry point; the complete package validator lives in tools/.
param([Parameter(Mandatory = $true)][string]$PackagePath)
$ErrorActionPreference = 'Stop'
$arguments = @{ PackagePath = $PackagePath }
if ([IO.Path]::GetFileName($PackagePath) -like '*-development.msix') {
    $arguments.ExpectedIdentity = [pscustomobject]@{
        Name = 'WardogsSlotSpot.Development'
        Publisher = 'CN=WardogsSlotSpot Development'
        PublisherDisplayName = 'WardogsSlotSpot Development'
    }
}
& (Join-Path $PSScriptRoot '../tools/Test-MsixPackage.ps1') @arguments