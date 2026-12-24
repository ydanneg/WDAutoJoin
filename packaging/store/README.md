# Microsoft Store preparation

The user created the **WARDOGS SlotSpot** MSIX/PWA record in Partner Center on
December 24, 2026. Package identity was copied from the supplied Product identity
screenshot. No package has been uploaded or submitted by these scripts.

Current local upload files, exact hashes and validation limits are recorded in
[STORE-UPLOAD.md](../../docs/STORE-UPLOAD.md). The handoff ZIP includes the
production MSIX, matching materials and selected cropped screenshots.
Open the [WARDOGS SlotSpot product page in Partner Center](https://partner.microsoft.com/en-us/dashboard/products/9NLCTSC4LQ7S/overview)
to manage this listing.

- Product ID: 9NLCTSC4LQ7S, recorded in product.json.
- Name: Synebot.WARDOGSSlotSpot.
- Publisher: CN=137FA3D6-A060-4010-8E65-2CBA643CCF23.
- Publisher display name: Synebot.
- Public support/privacy contact: wardogsslotspot@synebot.com (owner-supplied
  December 25, 2026; mailbox delivery not tested).

The repository and issue tracker are private. Do not enter their URLs as
customer-facing support, website or privacy-policy links. Use the email above;
leave the optional website field empty until a public product website exists.

[identity.json](identity.json) contains public package identifiers, not credentials.
The manifest template is [../AppxManifest.xml](../AppxManifest.xml).

## Build and verification

Run from the repository root with the .NET 10 SDK:

    dotnet test -c Release
    dotnet test -c Release -p:StoreBuild=true
    ./build.ps1
    ./build-msix.ps1
    ./verify-distribution.ps1
    ./.github/scripts/build-store-assets.ps1

Versions use three parts, defaulting to Directory.Build.props. -Version 1.0.0
or WARDOGSSLOTSPOT_RELEASE_VERSION selects the same version across all outputs.

- publish/win-x64/WardogsSlotSpot.exe: self-contained portable executable.
- publish/msix/WardogsSlotSpot-1.0.0.0-x64.msix: unsigned Store submission package.
- Adjacent .msix.json: identity, version, SHA-256 and staging directory.
- publish/store-assets/WardogsSlotSpot-1.0.0-store-assets.zip: materials bound to that MSIX.

MakeAppx/MakePri are discovered or restored as pinned SDK tools. The MSIX contains
the runtime, opt-in StartupTask, 45 PNG shell icons and resources.pri. Both the
manifest/executable version and actual image formats/dimensions are checked.

Build a local test package with ./build-msix.ps1 -Development. Its separate
WardogsSlotSpot.Development identity must never be submitted to Partner Center.
An unsigned MSIX cannot be installed by double-clicking on a normal Windows
device. See [tools/README.md](../../tools/README.md) for optional development
signing and [DISTRIBUTION.md](../../DISTRIBUTION.md) for full build/release details.

Earlier scripts/build-store.ps1 -Version 1.0.0.0 commands remain compatibility
wrappers and copy their outputs into dist/store/. Canonical new outputs use publish/.

## Listing materials

| Material | Path |
| --- | --- |
| English description | [listing-en-us.md](listing-en-us.md) |
| Russian description | [listing-ru-ru.md](listing-ru-ru.md) |
| Terms of use and game-account risk notice (English / Russian) | [TERMS.md](../../TERMS.md) |
| Localized features | [listing/README.md](listing/README.md) |
| Canonical privacy text | [privacy-policy.md](privacy-policy.md) |
| Russian privacy translation | [privacy/ru-ru.md](privacy/ru-ru.md) |
| Capability explanation and reviewer instructions | [certification-notes.md](certification-notes.md) |
| Artwork inventory and upload mapping | [assets/prepared/README.md](assets/prepared/README.md), [upload.json](assets/prepared/upload.json) |

Paste the reviewed privacy policy directly into Partner Center's policy-text
field, or provide a public HTTPS URL if preferred. Separate hosting is not
mandatory. Policy entry remains manual; no script uploads or verifies saved
Partner Center text. [Microsoft privacy/support fields](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/support-info).

Both listing descriptions include the account restriction/ban risk notice from
the terms of use. Keep this notice when copying the descriptions to Partner Center.

The release ZIP snapshots both listing/privacy languages and all existing English
artwork. It is an archive for review/manual entry, not an automatic submission.
The [cropped Store PNGs and real faction-waiting originals](assets/screenshots/README.md)
show the actual overlay beneath the cards, including a fully English game/app
candidate. Store copies use exact pixel duplication after cropping; originals
remain unchanged. Settings captures, Russian artwork and localized screenshot
review remain pending. Use
captures of the actual final version and review third-party image rights. The
existing ZIP does not include these new captures.

## First-submission checklist

- [x] Reserve the name and configure package identity.
- [ ] Review descriptions, localized features, policy and public support contact.
- [ ] Save privacy policy text or URL in Partner Center and verify it.
- [ ] Capture real screenshots and review artwork in the Store preview.
- [ ] Install/test the release package on a clean Windows x64 device without .NET.
- [ ] Check Start launch, tray/Exit, shortcuts, DPI and Russian/English interfaces.
- [ ] Check sign-in startup and Windows/user/policy disable behavior.
- [ ] Test real game selection, clicking, overlay and focus pausing.
- [ ] Test update/uninstall and legacy MSI migration/coexistence.
- [ ] Run Windows App Certification Kit and retain/review its report.
- [ ] Complete age ratings, category, markets, price and other product declarations.
- [ ] Review final package/version, reviewer notes and publishing settings before certification.

MSI and MSIX retain a shared legacy mutex. They may coexist on disk, but only
one instance runs. Disable the older MSI startup entry before testing Store
startup; this package does not uninstall the older application.

See [current handoff](../../docs/HANDOFF.md) for actual checks and
[initial validation snapshot](validation.md) for the earlier build record.
The [current package validation report](../../docs/STORE-VALIDATION.md) records
the rebuilt artifacts, installed-package lifecycle checks and WACK findings.
MakeAppx, unit tests and structural checks do not replace WACK or in-game testing.
