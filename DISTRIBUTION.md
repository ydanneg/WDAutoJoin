# Distribution

## Build and version

Run commands from the repository root on Windows. The layout follows QuietPlease:
root build scripts, application source under src/, package manifest under packaging/,
Store materials under packaging/store/, development helpers under tools/, and
ignored release outputs under publish/.

global.json selects stable .NET 10 SDKs, preferring an optional .tools/dotnet SDK
and otherwise the installed host. CI installs SDK 10.0.403. NuGet.Config defines
the public NuGet source. Builds do not overwrite APPDATA or move the user's caches.

Version precedence:

1. Explicit -Version MAJOR.MINOR.PATCH.
2. WARDOGSSLOTSPOT_RELEASE_VERSION in the current process.
3. The local/verification default in Directory.Build.props, currently 1.0.0.

Git tags do not select versions. Windows file/assembly and MSIX versions append
.0; product metadata uses the three-part version. Components are at most 65534.
MSI additionally limits major/minor to 255. Store packages require major >= 1.
Legacy 0.x versions remain buildable as portable EXE/MSI.

    ./build.ps1 -Version 1.0.0
    ./build-msix.ps1 -Version 1.0.0
    ./verify-distribution.ps1 -Version 1.0.0
    ./.github/scripts/build-store-assets.ps1 -Version 1.0.0

| Output | Purpose |
| --- | --- |
| publish/win-x64/WardogsSlotSpot.exe | Self-contained portable EXE |
| publish/msi/WardogsSlotSpot.msi | Per-user WiX installer, when -Msi is supplied |
| publish/msix/WardogsSlotSpot-VERSION.0-x64.msix | Unsigned package for the reserved Store identity |
| publish/msix/*.msix.json | Version, identity, hash and staging directory |
| publish/store-assets/WardogsSlotSpot-VERSION-store-assets.zip | Listing, policy and artwork snapshot bound to the exact MSIX |

Build MSI with the .NET 8 runtime, WiX 6.0.2 and WixToolset.UI.wixext/6.0.2.
The build finds wix on PATH or in .tools/wix:

    dotnet tool install wix --version 6.0.2 --tool-path .tools/wix
    ./.tools/wix/wix.exe extension add WixToolset.UI.wixext/6.0.2
    ./build.ps1 -Msi
    ./verify-distribution.ps1 -Msi

build.cmd forwards arguments to build.ps1. The previous scripts/build.ps1,
scripts/build-store.ps1, scripts/test-store-package.ps1 and build.bat commands
remain compatibility entry points. They call the canonical implementations;
build wrappers also copy results to their previous dist/ locations. The legacy
Store command still accepts a four-part version; root commands use three parts.
No wrapper derives a version from a Git tag.

## MSIX resources and testing

build-msix.ps1 uses packaging/AppxManifest.xml and the public Store identity in
packaging/store/identity.json. -Development uses a separate identity and filename,
which avoids replacing the production Store package during local testing.
Store/classic intermediate files remain separate in obj/store and bin/store.

MakeAppx and MakePri are discovered together from the Windows SDK, PATH or the
workspace cache. If unavailable, the pinned Microsoft.Windows.SDK.BuildTools
package is restored into .tools/windows-sdk. Both tools can be supplied explicitly.
Every publish uses a fresh staging directory, preventing stale payload files.

The package contains 45 PNG shell resources, including target-size and unplated
variants, plus resources.pri. MakePri indexes a separate input containing only
Assets/, so bundled .NET language DLLs do not introduce unrelated PRI warnings.
The package validator checks actual PNG formats/dimensions, required runtime files,
startup opt-in, package identity/architecture and matching executable/manifest versions.

Portable EXE, MSI and Store submission packages remain unsigned. The tracked
[development signing helper](tools/README.md) signs a separate test copy; it does
not trust certificates or install packages. No signing/trust/installation is
performed by builds or CI verification. MakeAppx validation is not WACK.

## GitHub workflows

- Verify main runs on main pushes, pull requests and manual dispatch. It tests
  classic and Store configurations, builds EXE/MSI/MSIX, verifies matching
  metadata, snapshots Store materials and tests bundle integrity guards.
- Release version runs manually with a required three-part version. It rejects
  existing tags/releases, runs the checks, then creates the tag at the checked-out
  commit and publishes EXE, MSI, unsigned MSIX and the matching Store ZIP.
- Build Microsoft Store package runs manually for a requested version and
  optionally the development identity. It uploads workflow artifacts without
  creating a GitHub release or contacting Partner Center.

This replaces the previous release-on-tag-push trigger. Pushing a tag no longer
publishes a release. Existing tags and releases are untouched. Actions are pinned
to commit SHAs. No workflow has been dispatched as part of this restructuring.

## Versioned Store materials

The Store ZIP includes all inventoried English artwork, upload selection, public
product/package identity, English/Russian listing Markdown and feature JSON,
English/Russian privacy text and certification notes. Its manifest records each
file's bytes and SHA-256, the release version, product ID and the exact MSIX hash.
Russian artwork and a complete localized screenshot set are still pending. The
[real application captures](packaging/store/assets/screenshots/README.md)
are separate from the existing bundle. English artwork is not a Russian screenshot set.

The validator rejects wrong versions/packages, tampered, missing or extra files,
duplicate names and unsafe ZIP paths. Validation does not extract files or
contact Store. Future retries should use the released ZIP with its matching MSIX,
preserving reviewed materials rather than using later source changes.

    ./.github/scripts/validate-store-assets.ps1 -ArchivePath publish/store-assets/WardogsSlotSpot-1.0.0-store-assets.zip -PackagePath publish/msix/WardogsSlotSpot-1.0.0.0-x64.msix -Version 1.0.0
    ./.github/scripts/test-release-version.ps1
    ./.github/scripts/test-store-assets.ps1

## First Store submission

The user has created the WARDOGS SlotSpot Partner Center record. Product identity
comes from the supplied screenshot; a live Store listing or certification result
has not been verified. First submission remains manual. This project has no
Store credentials, CLI uploader, certification trigger or automatic publication.

Review the released materials, enter Properties/listings, add real screenshots,
test the installed package and run WACK before submitting. You can paste privacy
text directly into Partner Center or provide a public HTTPS policy URL; separate
hosting is not mandatory. See [Microsoft support/privacy fields](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/support-info).

QuietPlease's existing draft uploader and tester-flight plans are not transferred:
they require separate product/account setup and verification after first publication.
See [Store preparation](packaging/store/README.md),
[comparison decisions](docs/PROJECT-STRUCTURE.md) and [handoff](docs/HANDOFF.md).
