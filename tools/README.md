# Development tools

Reusable helpers are tracked here. Generated SDK packages, local signing output
and test fixtures belong in ignored .tools/. Run commands from the repository root.

| Helper | Use |
| --- | --- |
| Find-PackagingTools.ps1 | Locate a paired MakeAppx/MakePri toolset, restoring pinned SDK tools if needed |
| Test-MsixPackage.ps1 | Check identity/version/runtime/startup, PRI and all 45 PNG assets |
| Sign-DevelopmentMsix.ps1 | Sign a separate MSIX copy for local testing, with a new non-exportable certificate |

The main build entry points are [build.ps1](../build.ps1) and
[build-msix.ps1](../build-msix.ps1). Release ZIP helpers and offline regression
checks are documented under [.github/scripts](../.github/scripts/README.md).

## Optional development signing

This helper was adapted from the user's QuietPlease tool. It reads the package
Publisher, creates a short-lived current-user code-signing certificate with a
non-exportable private key, signs a unique copy, exports only the public
certificate, and records the paths/thumbprint in state.json. The original MSIX
must remain unchanged. Failed signing removes the newly created private key.

Build with the separate development identity and validate inputs first:

    ./build-msix.ps1 -Development
    ./tools/Sign-DevelopmentMsix.ps1 -PackagePath publish/msix/WardogsSlotSpot-1.0.0.0-x64-development.msix -WhatIf

Pass -SignToolPath when SignTool is not installed/on PATH. SDK BuildTools restored
by the MSIX build include x64/signtool.exe in .tools/windows-sdk.

Run without -WhatIf only when you intend to create a test certificate and signed
copy. The helper does not trust a certificate or install/launch/uninstall the app.
Certificate trust and installation are separate test-device steps. Use the
development identity for routine tests; do not substitute it for the reserved
production identity in Partner Center.

The unsigned Store package remains the submission artifact. No development
certificate is created, trusted or distributed by the build/release workflows.
