# Alignment with QuietPlease

Reference: the user's QuietPlease repository at commit
05d2111fe7c00d38464fad680274ab22e1b1c46a, inspected on December 24, 2026.
The clean local checkout matched the remote HEAD queried through Git. QuietPlease
was read only; no files, branches or settings in that project were modified.

## Adopted conventions

| Area | WARDOGS SlotSpot after alignment |
| --- | --- |
| App source | src/WardogsSlotSpot, with existing focused classes |
| Root entry points | build.ps1, build.cmd, build-msix.ps1, build-version.ps1, verify-distribution.ps1 |
| Version and SDK | Directory.Build.props, global.json, explicit workflow version input |
| Package manifest | packaging/AppxManifest.xml |
| Release output | publish/win-x64, publish/msi, publish/msix, publish/store-assets |
| Store copy | packaging/store/listing-en-us.md and listing-ru-ru.md |
| Structured features | packaging/store/listing/en-us.json and ru-ru.json |
| Privacy translations | Canonical privacy-policy.md plus privacy/ru-ru.md |
| Artwork selection | Existing inventory plus assets/prepared/upload.json |
| Shell integration | 45 target-size/altform PNGs indexed by MakePri |
| CI | Verify main, manual versioned release, SHA-pinned actions |
| Release materials | Versioned ZIP with file hashes and exact MSIX binding |
| Development helpers | tools/ with README, package verification and optional signing |
| Durable guidance | AGENTS.md, DISTRIBUTION.md, docs/HANDOFF.md |

## Existing SlotSpot strengths retained

- There is already an xUnit project, with regression coverage for real/synthetic
  card images, focus changes, click timing and settings migration. QuietPlease's
  current tree has no application unit-test project. Keep the tests; do not
  replace them with distribution smoke checks.
- Development MSIX uses a different package identity. QuietPlease's documented
  local test packages share the Store identity and require more careful isolation.
- Store/classic builds use separate intermediate/output folders, preventing
  framework and compile-symbol restore conflicts.
- MSI is a current supported installation channel with legacy upgrade GUIDs.
  QuietPlease has retired its installer, which is not a reason to remove this MSI.
- SlotSpot's WinForms entry point already selects PerMonitorV2. QuietPlease's WPF
  system-DPI setup is framework-specific; copying it would change intended scaling.
- SlotSpot's small focused classes suit its current application. There is no
  architectural benefit in replacing them with QuietPlease's MainWindow partials
  or migrating the UI framework solely to match filenames.

## QuietPlease strengths applied with adjustments

Unified version input and EXE/MSIX checks prevent release/package mismatches.
The shared resolver additionally enforces MSI limits and preserves explicit
legacy 0.x EXE/MSI builds. Root entry points are consistent while previous
commands remain wrappers, reducing disruption for existing users.

The MakePri design is narrowed to shell assets instead of indexing the entire
self-contained .NET payload. PNG dimensions are checked as well as file presence.
The SDK-tools fallback is retained so a full Visual Studio install is unnecessary.

Store materials are bundled with each release, but no unconfigured Store API
uploader is introduced. WARDOGS SlotSpot is awaiting first publication, so draft,
certification and launch automation would be premature. QuietPlease's microphone
permissions, NAudio notices, private support address and product-specific Store
settings are not relevant to SlotSpot.

QuietPlease's explicit per-channel settings isolation is useful when independent
simultaneous installs are a product goal. SlotSpot currently shares its instance
mutex with legacy versions and migrates legacy preferences. This restructuring
preserves that behavior; changing coexistence/migration needs a separate tested
product decision.

## Validation boundaries

See [HANDOFF.md](HANDOFF.md) for checks actually run. Structure alignment and
passing builds do not establish installed lifecycle behavior, live game
compatibility, WACK certification or a successful hosted release.
