# CI and release helpers

| File | Purpose |
| --- | --- |
| test-release-version.ps1 | Explicit/environment/default precedence, tag independence, legacy versions and invalid inputs |
| build-store-assets.ps1 | Snapshot inventoried artwork and bilingual listing/privacy materials, bound to the built MSIX |
| validate-store-assets.ps1 | Read-only ZIP integrity, exact package binding and path/inventory validation |
| test-store-assets.ps1 | Rejection checks using mutated copies of an actual release bundle |

Run version checks directly. Bundle regression checks require the matching MSIX
and Store ZIP to have been built first. Work files stay under ignored .tools/.
These helpers never call Partner Center, sign or install packages, create tags
or publish releases. The final explicit GitHub release step lives in release.yml.

The ZIP format is local to this project, not a claim of compatibility with the
QuietPlease uploader's schema. It contains English artwork and both listing/
privacy languages; Russian artwork and real screenshots remain separate work.
