#requires -Version 5.1
[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
if (-not ('SlotSpotScreenshotCrop' -as [type])) {
    Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System;
using System.Drawing;
using System.Drawing.Imaging;

public static class SlotSpotScreenshotCrop
{
    public static void Write(string sourcePath, string cropPath, string uploadPath)
    {
        Rectangle bounds = new Rectangle(928, 526, 704, 432);
        using (Bitmap source = new Bitmap(sourcePath))
        {
            if (source.Width != 2560 || source.Height != 1440)
                throw new InvalidOperationException("Reviewed capture dimensions changed.");
            using (Bitmap crop = source.Clone(bounds, PixelFormat.Format24bppRgb))
            using (Bitmap upload = new Bitmap(1408, 864, PixelFormat.Format24bppRgb))
            {
                // Exact integer pixel duplication: no filtering or generated pixels.
                for (int y = 0; y < crop.Height; y++)
                    for (int x = 0; x < crop.Width; x++)
                    {
                        Color pixel = crop.GetPixel(x, y);
                        for (int dy = 0; dy < 2; dy++)
                            for (int dx = 0; dx < 2; dx++)
                                upload.SetPixel(x * 2 + dx, y * 2 + dy, pixel);
                    }
                crop.Save(cropPath, ImageFormat.Png);
                upload.Save(uploadPath, ImageFormat.Png);
            }
            // Verify saved files against every decoded pixel in the original crop.
            using (Bitmap crop = new Bitmap(cropPath))
            using (Bitmap upload = new Bitmap(uploadPath))
            {
                for (int y = 0; y < bounds.Height; y++)
                    for (int x = 0; x < bounds.Width; x++)
                    {
                        int expected = source.GetPixel(bounds.X + x, bounds.Y + y).ToArgb();
                        if (crop.GetPixel(x, y).ToArgb() != expected)
                            throw new InvalidOperationException("Crop pixels changed.");
                        for (int dy = 0; dy < 2; dy++)
                            for (int dx = 0; dx < 2; dx++)
                                if (upload.GetPixel(x * 2 + dx, y * 2 + dy).ToArgb() != expected)
                                    throw new InvalidOperationException("Upload pixels changed.");
                    }
            }
        }
    }
}
'@
}

$root = Split-Path $PSScriptRoot -Parent
$captures = Join-Path $root 'packaging/store/assets/screenshots'
$plans = @(
    @{ directory = ''; sourceSha256 = 'C5B351D76F25D46F9BE8093F275C412DC28DA66FB08101C7F707A18D5F133F76' },
    @{ directory = 'en-us'; sourceSha256 = '3D4246470CAFB8786EB8AF65D5E6D5046016D6913CF75AC1FEF1F134B507B24B' }
)
$records = @()
foreach ($plan in $plans) {
    $folder = $captures
    if ($plan.directory) { $folder = Join-Path $folder $plan.directory }
    $source = Join-Path $folder 'faction-waiting-green-2560x1440.jpg'
    if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash -cne $plan.sourceSha256) {
        throw "The reviewed original changed: $source"
    }
    $cropFolder = Join-Path $folder 'cropped'
    $uploadFolder = Join-Path $folder 'upload'
    New-Item -ItemType Directory -Force -Path $cropFolder, $uploadFolder | Out-Null
    $crop = Join-Path $cropFolder 'faction-waiting-green-704x432.png'
    $upload = Join-Path $uploadFolder 'faction-waiting-green-1408x864.png'
    [SlotSpotScreenshotCrop]::Write($source, $crop, $upload)
    if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash -cne $plan.sourceSha256) {
        throw "Original was modified: $source"
    }
    $prefix = ''
    if ($plan.directory) { $prefix = $plan.directory + '/' }
    $records += [ordered]@{
        source = $prefix + 'faction-waiting-green-2560x1440.jpg'
        sourceSha256 = $plan.sourceSha256.ToLowerInvariant()
        crop = [ordered]@{
            file = $prefix + 'cropped/faction-waiting-green-704x432.png'
            x = 928; y = 526; width = 704; height = 432
            sha256 = (Get-FileHash -LiteralPath $crop -Algorithm SHA256).Hash.ToLowerInvariant()
        }
        upload = [ordered]@{
            file = $prefix + 'upload/faction-waiting-green-1408x864.png'
            width = 1408; height = 864; scale = 2
            method = 'Exact 2x2 pixel duplication; no smoothing or generation'
            sha256 = (Get-FileHash -LiteralPath $upload -Algorithm SHA256).Hash.ToLowerInvariant()
            bytes = (Get-Item -LiteralPath $upload).Length
        }
        everyPixelVerified = $true
    }
}
$metadata = [ordered]@{ schemaVersion = 1; captures = $records }
$utf8 = New-Object Text.UTF8Encoding($false)
[IO.File]::WriteAllText((Join-Path $captures 'crops.json'), ($metadata | ConvertTo-Json -Depth 10), $utf8)
Write-Host 'Prepared 2 native PNG crops and 2 Store PNG copies (1408 x 864).'
Write-Host 'Verified every saved pixel and both unchanged original SHA-256 hashes.'
