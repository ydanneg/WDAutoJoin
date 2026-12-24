# Session handoff

Last updated: December 24, 2026.

## Latest work

Revised English/Russian Store descriptions to emphasize automatic monitoring and
click attempts after a single faction selection, without constant manual checking.
Documented Ctrl+Alt+left-click outside the cards within the game window as another
way to stop, alongside the stop shortcut and tray menu. Synchronized feature JSON,
README and certification notes. Confirmed the existing selection path stops the
current monitor before attempting card detection; application code is unchanged.
Reviewed the diff, Markdown links/paths and JSON feature consistency/lengths.
No application rebuild or release-bundle regeneration was needed for these text
edits; existing generated archives retain their original listing snapshot.

Aligned build/distribution structure with the user's QuietPlease repository,
whose clean local checkout matched remote HEAD
05d2111fe7c00d38464fad680274ab22e1b1c46a. QuietPlease was not modified.
Decisions and deliberately retained differences are in
[PROJECT-STRUCTURE.md](PROJECT-STRUCTURE.md).

- Root build.ps1, build.cmd, build-msix.ps1, build-version.ps1 and
  verify-distribution.ps1 are canonical. Generated outputs now use publish/.
- Added stable .NET SDK selection, shared default version, explicit version
  precedence and a single NuGet source. Git tags no longer supply versions.
- Preserved MSI and its upgrade identities. Earlier scripts/ commands and
  build.bat remain wrappers, including explicit legacy 0.x EXE/MSI builds.
- Moved the package manifest/SDK-tools project under packaging/ and full
  listing Markdown to listing-en-us.md/listing-ru-ru.md. Added feature JSON,
  Russian privacy text and explicit artwork selection.
- MSIX includes 45 shell images plus resources.pri; only Assets are indexed.
  Windows SDK tools can be restored into the workspace. Separate Store/classic
  intermediates and the development package identity are retained.
- Added Verify main and manual version-input releases, with SHA-pinned actions.
  A release now contains portable EXE, MSI, unsigned MSIX and a Store materials ZIP.
  Tag pushes no longer publish releases. No workflow was dispatched.
- Store ZIP snapshots 20 source files and binds them to the exact MSIX via SHA-256.
  The read-only validator checks version/product/package binding, all file
  hashes/sizes, inventory completeness, duplicate names and unsafe paths.
- Adapted the optional development-signing helper from QuietPlease, with a
  documented -WhatIf preflight. No certificate/trust changes were performed.
- Corrected earlier privacy delivery guidance: Partner Center accepts policy text
  directly as well as a public HTTPS policy URL; separate hosting is not mandatory.

## Validation performed

| Check | Result |
| --- | --- |
| Classic xUnit configuration | 48 passed |
| Store xUnit configuration | 53 passed |
| Legacy scripts/build.ps1 -Tag v0.1.1 | Passed; EXE built and copied to dist |
| Root build.ps1 -Msi, default 1.0.0 | Passed; EXE and MSI built |
| Root production MSIX, 1.0.0.0 | Passed |
| Legacy development MSIX wrapper, 1.0.0.0 | Passed; separate identity and output |
| verify-distribution.ps1 -Msi | Passed; EXE/MSIX/MSI versions and package metadata agree |
| PNG/PRI validation | All 45 image dimensions/formats checked; PRI dump confirmed 45 candidates under Assets |
| Version resolver regression checks | Passed; precedence, malformed input, tag independence and legacy versions |
| Store ZIP build/validation | Passed; 20 files bound to the exact production MSIX |
| Bundle rejection regression checks | Wrong release, wrong MSIX bytes, tampering, missing/extra files, duplicate and parent paths rejected |
| PowerShell parser and actionlint | Passed |
| Development signing helper -WhatIf | Passed; no certificate, signature or installation created |

WiX 6.0.2/UI extension and pinned Windows SDK BuildTools were restored locally
for validation. Test work, SDK tools and generated packages remain ignored.
Initial MakePri indexing of the complete .NET publish produced language-resource
warnings; indexing only the shell assets removed those warnings. The final PRI
was dumped and inspected. Unit tests/builds used the installed SDK 10.0.403.

An interactive shell script call was blocked by the local PowerShell execution
policy during an auxiliary PRI check. It was retried using the native SDK tool;
the check passed. The Windows execution policy was not changed.

## Outputs

- publish/win-x64/WardogsSlotSpot.exe
- publish/msi/WardogsSlotSpot.msi
- publish/msix/WardogsSlotSpot-1.0.0.0-x64.msix
- publish/msix/WardogsSlotSpot-1.0.0.0-x64-development.msix
- publish/store-assets/WardogsSlotSpot-1.0.0-store-assets.zip

These are local validation builds. The default 1.0.0 is not a claim that a release
has been created or selected for publication. Store submission MSIX is unsigned;
development MSIX must not be uploaded to Partner Center.

## Remaining work

- Review real screenshots, Russian artwork, listing/privacy text and support contact.
- Complete/verify Partner Center product fields and saved policy text/URL.
- Test installed package startup, upgrades, uninstall and migration on a clean device.
- Test the real game, shortcuts, tray, focus pausing, overlay and display scaling.
- Run/review WACK. Unit/structural checks do not establish Store certification.
- Run the new hosted workflows when authorized; local lint/builds do not prove
  hosted execution. First Store upload and certification remain manual.

The local alignment did not create a commit, push, GitHub release, Store upload,
certification request, certificate/trust change or package installation.
The owner subsequently authorized committing these reviewed changes and pushing
them to main. The push triggers Verify main; release and Store publication remain
separate manual operations.
The earlier preparation record is [validation.md](../packaging/store/validation.md).
