# WARDOGS SlotSpot — project guidance

Read README.md for behavior, DISTRIBUTION.md for builds/releases, and
docs/HANDOFF.md for recent validation and remaining work. Keep this guidance
durable; record substantive changes and actual checks in the handoff.

## Structure and checks

- Application code lives in src/WardogsSlotSpot; unit/regression tests and original
  fixtures live in tests/. Keep existing focused classes and WinForms conventions.
- Root build.ps1/build-msix.ps1/build-version.ps1/verify-distribution.ps1 are
  canonical. scripts/ contains compatibility entry points. Output goes to publish/.
- Package manifest is packaging/AppxManifest.xml; public identity and reviewed
  Store drafts live in packaging/store/. Generated tools/output remain ignored.
- tools/ contains reusable development helpers; read tools/README.md before use.
- For application changes run dotnet test -c Release and the Store configuration
  with -p:StoreBuild=true. For packaging/version changes also run the root builds,
  distribution verification and relevant .github/scripts regression checks.
- Versions come from explicit parameters, WARDOGSSLOTSPOT_RELEASE_VERSION or
  Directory.Build.props. Git tags are release outputs, never build-version inputs.
- Documentation changes require link/path and diff review; do not rebuild the
  application solely for wording edits.

## Behavior and release boundaries

- Preserve user-controlled selection/stop shortcuts, focus pausing, click
  cancellation, legacy settings migration and the shared legacy instance mutex.
- Keep classic and Store build intermediates separate. Store startup uses
  StartupTask and respects Windows/user/policy disables. Development packages
  use a separate identity; production identity must match Partner Center exactly.
- Keep MSI upgrade/component identities and per-user installation behavior.
- Build/test preparation does not imply a Store upload, certification or launch.
  No Store publication automation is currently configured.
- The signing helper creates only local-test copies/certificates when invoked
  without -WhatIf. Trust and installed lifecycle checks are separate operations.
- Preserve package/artwork/listing provenance: release ZIP files must stay bound
  to the exact released MSIX. Never use newer source assets for an older bundle.
