# Store upload files

Application built from clean `main` commit
`b9952e54c58e7c77ccc5bf885fc057603fff737b`, version **1.0.0.0**, x64.
Listing/privacy materials were subsequently revised in the working tree on
December 25, 2026. Their exact files/hashes are captured in the new kit manifest.
This is the first-submission candidate, not a published release.

## Files

Upload this application package in Partner Center's **Packages** section:

`publish/store-upload/WardogsSlotSpot-1.0.0-b9952e5-privacy-20261225/WardogsSlotSpot-1.0.0.0-x64.msix`

SHA-256: `A047B2A17BA17EC085671A0990D5431BB321BC8CF05D6E4BF00156E53938999B`.

The complete local handoff kit is:

`publish/store-upload/WardogsSlotSpot-1.0.0-b9952e5-privacy-20261225.zip`

SHA-256: `4697D92DB62AB3D2B133350F3468BC8C04ACD267C10B8CB58E269300F78C2B66`.

The kit contains the MSIX, English/Russian listing and privacy text, artwork,
terms, two cropped PNG screenshots, plain-text privacy copies, instructions and
hash manifests. Upload the
MSIX as the application package; the handoff ZIP is for local organization.
Its 29 entries were checked for inventory, sizes and SHA-256, including its
manifest. All contents are bound to the exact MSIX, application revision and
declared working-tree materials snapshot. The previous kit is retained under
its original name, `WardogsSlotSpot-1.0.0-b9952e5.zip`, with the older policy text.

The canonical materials-only snapshot was also regenerated:
`publish/store-assets/WardogsSlotSpot-1.0.0-store-assets.zip`, SHA-256
`9592237BB60CC4BC9B3B80211606308C2349BD90B5D0998C0098CB77335D3477`.
It has 20 source files and its own manifest bound to this MSIX. The outer handoff
kit includes those files under `materials/` and adds the cropped screenshots.
The December 24 materials ZIP for this same MSIX is retained under
`publish/store-upload-archive/1.0.0-a047b2a17ba1-privacy-20261224/`.
An earlier materials ZIP under `publish/store-upload-archive/1.0.0-8d4ba4baba0e/`
belongs to the older application build.

## Privacy and support update

The private repository/issue tracker is no longer listed as customer support
or a public product website. Both listing drafts and both expanded policies use
the owner's supplied contact, **wardogsslotspot@synebot.com**. Mailbox creation,
delivery and monitoring have not been tested; no email was sent.

The kit root includes `privacy-policy-en-us.txt` and `privacy-policy-ru-ru.txt`
for manual copying into Partner Center. These are plain-text forms of the
canonical policies, without Markdown heading/link markup. The underlying MSIX
hash remains unchanged; no application rebuild was needed for wording changes.

## Identity and screenshots

- Partner Center product page: [WARDOGS SlotSpot](https://partner.microsoft.com/en-us/dashboard/products/9NLCTSC4LQ7S/overview).
- Name: `Synebot.WARDOGSSlotSpot`.
- Publisher: `CN=137FA3D6-A060-4010-8E65-2CBA643CCF23`.
- Publisher display name: `Synebot`.
- Product ID: `9NLCTSC4LQ7S`.
- `screenshots/faction-waiting-en-us.png`: English game and app.
- `screenshots/faction-waiting-ru-game-en-banner.png`: Russian game, English app
  banner; this is not a fully Russian application screenshot.

Both PNGs are 1408 x 864, cropped from the real originals and enlarged through
exact 2x2 pixel duplication. Their hashes, original hashes, crop coordinates and
language notes are in the kit manifest. No generated preview is included.

The MSIX is the unsigned production Store artifact, with the .NET runtime
included. It has no development identity or test certificate. Microsoft accepts
MSIX as an application package and re-signs packages during publishing after
certification; see [package requirements](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/app-package-requirements).

## Checks and limits

- Root production MSIX build passed, including identity/version/x64, runtime,
  opt-in StartupTask, PRI and all 45 PNG shell resources.
- Root distribution verification passed using the existing matching-version
  portable EXE. The running portable app was not replaced or restarted.
- Version-resolution regressions passed. The materials ZIP rejected wrong
  versions, different package bytes, tampering, missing/extra files, duplicate
  entries and unsafe paths.
- The upload kit's MSIX hash matches the root production package. Its PNG
  dimensions, format and hashes match the reviewed screenshot inventory.
- The last checks of this application code passed 63 classic and 68 Store tests;
  unit tests were not repeated solely for this packaging operation.
- Publish emitted NU1900 because NuGet vulnerability metadata was unavailable.
  Successful compilation is not a vulnerability audit.
- WACK was **not rerun on this new package**. The previous development-package
  run against `a0f122c` ended with WARNING (22 PASS, one optional blocked-executables
  FAIL, one DPI WARNING). See the [historical report](STORE-VALIDATION.md).
- Clean-device and actual sign-in startup checks remain pending. The historical
  installed-package test does not certify this new build.

No package was installed, signed locally, uploaded, submitted for certification
or published during this preparation. No GitHub release or tag was created.
