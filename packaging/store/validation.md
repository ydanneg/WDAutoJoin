# Initial preparation snapshot

This records checks before the QuietPlease structure alignment. See [current handoff](../../docs/HANDOFF.md) for new paths and the latest validation.

# Local validation — December 24, 2026

Test environment: Windows x64, .NET SDK 10.0.403; MakeAppx 10.0.26100.9457.

| Check | Result |
| --- | --- |
| `dotnet test -c Release` | Passed: 48 tests |
| `dotnet test -c Release -p:StoreBuild=true` | Passed: 53 tests |
| Existing `scripts/build.ps1 -Tag v0.1.1` portable build | Passed |
| `scripts/build-store.ps1 -Development -Version 1.0.0.0` | Passed |
| `scripts/build-store.ps1 -Version 1.0.0.0 -IdentityPath packaging/store/identity.json` | Passed |
| Identity inside the final MSIX matches the Partner Center screenshot/configuration | Passed: Name, Publisher, PublisherDisplayName and version checked |
| MakeAppx manifest and package validation | Passed |
| MSIX runtime payload, startup declaration and PNG dimensions | Passed |
| Reject zero major version, nonzero revision, overflow, absent identity and example placeholders | Passed |
| `git diff --check` | Passed |
| NuGet vulnerability lookup | Unavailable: network access to api.nuget.org was blocked (NU1900); restore/build used cached dependencies |
| Manual GitHub Actions workflow | Added; not executed on GitHub |
| Installed MSIX, startup at sign-in, update and uninstall | Not run |
| Clean-device and live-game checks | Not run |
| Windows App Certification Kit | Not run |
| Partner Center app record and package identity | Record created by the user; identity copied from the supplied Product identity screenshot |
| Partner Center upload and certification | Not run; nothing submitted |

The generated `dist/store/WardogsSlotSpot-1.0.0.0-x64.msix` is unsigned and uses
the reserved `Synebot.WARDOGSSlotSpot` identity with publisher display name
`Synebot`. Its manifest identity matches [identity.json](identity.json).
The separate `*-development.msix` uses `WardogsSlotSpot.Development` and must not
be submitted to Partner Center.
See [README.md](README.md) for installation/testing options and the remaining
submission checklist. Passing unit and structural package checks does not imply
that Microsoft Store certification has passed.
