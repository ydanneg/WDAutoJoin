# Session handoff

Last updated: December 25, 2026.

## Latest work

Compared the local QuietPlease canonical privacy policy/translation read-only at
the owner's request. Expanded WARDOGS policies to cover publisher/scope, initial
whole-window capture, local screen processing, global input hooks, settings and
timestamped exception logs, legacy migration/shared storage, startup registration,
retention/deletion and voluntary support correspondence. English is 914 words;
Russian is 802. Cross-checked these disclosures against app source; no microphone
or unrelated QuietPlease behavior was carried over.

The owner clarified that the repository/tracker is private and supplied
wardogsslotspot@synebot.com. Replaced the private issue/website URLs in both policy
and listing languages with this public support/privacy contact. Updated the
policy date to December 25 and documented mailbox delivery as untested; no email
or mailbox creation was performed. No public policy site was created.

Preserved the previous kit/materials snapshot, rebuilt the 20-file materials ZIP
against the unchanged A047B2A1 production MSIX, and created a distinct
publish/store-upload/WardogsSlotSpot-1.0.0-b9952e5-privacy-20261225.zip.
The new kit has 29 verified entries, adding plain-text English/Russian policies.
Manifest explicitly identifies application commit b9952e5 and working-tree
materials revision, public email and exact file hashes. All seven bundle guard
regressions passed. The previous C7C30E11 upload ZIP remains unchanged. Reviewed
both languages, customer-facing private-link removal, Markdown paths and diff.
Application build/tests were not repeated solely for text changes; no upload,
publication, signing or install. Latest paths/hashes are in STORE-UPLOAD.md.

Prepared a fresh production MSIX 1.0.0.0 from clean main b9952e5 and a matching
20-file canonical Store materials ZIP. Root MSIX build/identity/runtime/startup/
PRI/45 PNG validation and distribution verification passed. Version regression
checks and all seven archive rejection cases passed. NU1900 remained an offline
vulnerability-metadata warning. Existing matching-version portable output was
reused; the user's running app was not replaced or restarted.

Assembled publish/store-upload/WardogsSlotSpot-1.0.0-b9952e5.zip with the exact
MSIX, materials, both cropped PNGs, terms, README and provenance manifest. Verified
all 27 ZIP entries, including manifest, against source sizes and SHA-256. The
canonical materials ZIP remains 20 files; screenshots are added in the outer
upload kit. Exact paths/hashes and outstanding checks are in
[STORE-UPLOAD.md](STORE-UPLOAD.md). The older materials ZIP was archived before
regeneration; its MSIX hash differs from the fresh build. The prior validation
report is historical. WACK was not rerun and previous warnings remain; last
application unit checks were 63 classic/68 Store. No upload, signing, install,
certification, release/tag or publication occurred. Preparation used local
ignored orchestration helpers; temporary ZIP path normalization was corrected
before the final inventory/hash check passed.

At the owner's explicit request to crop using code, prepared two Store PNG copies
from the real captures: crop (928, 526, 704, 432), then exact 2x pixel duplication
to 1408 x 864. Original JPEGs remain unchanged. Added
tools/Prepare-StoreScreenshots.ps1 and screenshots/crops.json with source/output
hashes and processing provenance. The helper executed successfully and compared
every saved crop pixel and each 2x2 upload block against the decoded original;
both source SHA-256 hashes were unchanged. Inspected both output images. Removed
screen edges, FPS/controls and excess background while retaining the whole card
dialog and actual banner. Earlier imagegen previews altered details and are not
selected; only the deterministic PNG copies are Store upload candidates. English
game/app and Russian game/English app copies are distinguished in the capture
index. Microsoft's current desktop screenshot guidance requires PNG, minimum
1366 x 768 and maximum 50 MB. No Store upload, archive regeneration or application
rebuild was needed for this asset-only step. Reviewed links/paths and diff.

Added the explicit, process-only `--capture-banner` launch flag for real Store
screenshots. Normal launches continue to exclude the status banner from capture;
the flag allows capture without changing saved settings or startup registration.
Keep the banner outside the card row during this session. Exit and relaunch
without the flag afterward. Usage is in [tools/README.md](../tools/README.md).
Classic tests: 63 passed. Store tests: 68 passed. Root portable build 1.0.0 passed
(existing NU1900 vulnerability-metadata network warning). MSIX/MSI and the bound
Store ZIP were not rebuilt and do not yet include this code change.

Captured the actual game selection screen twice at 2560 x 1440, saved as original
JPEGs under ignored publish/store-screenshots/2026-12-24. Both captures omit the
banner and are not approved Store screenshots. The first restart attempt was
interrupted by physical Escape; on the next turn stopped monitoring with the
existing shortcut, stopped the workspace dist copy and launched
publish/win-x64/WardogsSlotSpot.exe --capture-banner as the actual user with
WindowStyle Normal. Faction selection must be repeated before capturing the
banner.

Subsequently captured the actual green waiting banner beneath the faction cards
at 2560 x 1440, saved the original JPEG under
[packaging/store/assets/screenshots](../packaging/store/assets/screenshots/README.md),
and recorded its SHA-256/provenance. App text is English and game text is Russian;
this is a candidate, not a complete localized Store screenshot set. No crop,
resize or compositing was applied. Stopped monitoring with Ctrl+Alt+F10 and
restarted the exact workspace portable EXE without --capture-banner. Selection
must be repeated to resume monitoring. Existing Store ZIP/MSIX remain unchanged.

At the owner's request, started another --capture-banner session for a fully
English game/app capture. Captured SELECT FACTION with the actual green waiting
banner at 2560 x 1440, saved the original unedited JPEG in
packaging/store/assets/screenshots/en-us, and recorded its SHA-256 in the capture
index. Stopped monitoring with Ctrl+Alt+F10 and relaunched the same portable EXE
without the flag. Game language remains English. No additional application code
or build changes were needed; MSIX/Store ZIP were not regenerated.

Updated both privacy policies to disclose locally saved click-delay ranges.
Rebuilt production/development MSIX 1.0.0.0 and the matching 20-file Store ZIP;
distribution, version and bundle-integrity regression checks passed. Exact
artifact hashes and validation evidence are in [STORE-VALIDATION.md](STORE-VALIDATION.md).
Production/development EXE and DLL payloads match; only manifest/block map/PRI differ.

Installed a signed development copy with a one-day non-exportable test
certificate. CurrentUser trust was insufficient (0x800B0109) and was removed;
the owner authorized UAC, then the certificate was trusted in LocalMachine
TrustedPeople. Installation, Start registration, removal/reinstallation and
packaged launch passed. Original classic settings remained unchanged.
WACK 10.0.26100.9457 completed: overall WARNING, 22 PASS, one optional
Blocked executables FAIL and one required DPI WARNING. The installed running
process was separately confirmed PerMonitorV2 through the Windows DPI API.
No WACK result was suppressed or rewritten; diagnostics remain ignored locally.

The owner selected a faction in the real game and confirmed the overlay.
Read-only window diagnostics confirmed focus-pause/resume and Ctrl+Alt+F10 stop.
Installed Settings showed the correct four ranges; saving reaction 0–181 was
confirmed on disk. This host writes Store settings to the shared classic
APPDATA path, so both privacy texts now disclose possible shared storage.
The exact original settings file was restored and its SHA-256 verified.

StartupTask toggling passed (0→2→0). Disabling only the development entry in
Windows Startup Apps set State=1 and disabled the app's checkbox with the Windows
management explanation. Enabling in Windows restored app control; the task was
returned to disabled before removal. The existing classic startup entry was not
changed. Removed the test package, LocalMachine/User TrustedPeople trust, and
the CurrentUser signing certificate/private key. Cleanup was verified.
WACK warnings remain documented, and a real automatic click/join on an opening,
post-sign-in startup, policy enforcement, clean-machine tests and visual settings
reload after restart remain unconfirmed. Updated/revalidated the matching Store
ZIP after the shared-storage disclosure; see the report for the final hashes.

Added the Russian [click timing guide](CLICK-TIMING.md) and linked it from README.
Documented all four default lower/upper bounds, preservation of earlier lower
values, inclusive per-attempt random sampling, fixed-delay behavior, limits,
save/reset and saved-setting precedence. Included pending-click cancellation,
retry timing and the four BuildConfig constant pairs. Expanded the README
explanation and completed its upper-bound configuration examples.
Documentation-only update: reviewed relative links/paths and diff; no rebuild.

Changed the default click ranges at the owner's request: reaction 0–180 ms,
hold 30–90 ms, cursor return 30–120 ms and retry 125–500 ms. Kept all four
previous lower values and added corresponding Max constants in BuildConfig.
Reset delays uses the new ranges. Explicit saved ranges, including fixed
legacy values, still take precedence and are not rewritten.

Validation for this update: classic xUnit 63 passed; Store xUnit 68 passed.
Exact-deadline monitor regressions now explicitly supply fixed timings instead
of depending on randomized product defaults. Added a round-trip regression
confirming saved fixed ranges survive the default change. The ignored STA
settings harness passed expansion/save/reset checks in English and Russian;
inspected the rendered Russian form with all four correct ranges. Root portable
build passed (NU1900 vulnerability-metadata warning due to network access).
Stopped the previous workspace test instance, rebuilt, and relaunched the new
portable EXE as the actual user with WindowStyle Normal. The user's settings
file has no click_timing override, so the new defaults apply without changing
their saved shortcuts, overlay offset or startup choice. Updated README and
certification notes; reviewed Markdown links/paths and diffs. MSIX/MSI/Store
materials archives were not rebuilt and retain their prior contents.

Added bilingual TERMS.md at the owner's request, explicitly stating that using
the utility is not guaranteed to comply with game/server rules or remain free of
account restrictions, suspension or bans. The notice covers future rule/anti-cheat
changes and states that randomized delays do not guarantee undetectability or
protection from sanctions. Included the notice in both Store listing descriptions
and the root README, and linked the terms from the Store materials index.
This wording does not assert that WARDOGS currently bans users of the utility.
Reviewed the diff and Markdown links/paths; no application rebuild was needed.
Existing release archives retain their original listing snapshot.

Follow-up validation: classic xUnit 62 passed; Store xUnit 67 passed. Added
regressions for randomized hold/cursor-return bounds across 30 attempts,
randomized retry bounds across five attempts, and stopping a pending reaction
without any mouse input. Moved the default reaction delay (still 0 ms) into
BuildConfig.ReactionDelayMs. Root portable build passed again.

Interactive launch troubleshooting: a normal sandbox Start-Process launches as
codexsandboxoffline, so its tray is not the user's tray. That isolated instance
was stopped. A user-context launch with -WindowStyle Hidden created a second
problem: the first Settings form was managed-visible but hidden natively. An
ignored WinExe/STA reproduction confirmed IsWindowVisible=false for Hidden and
true for Normal with the same SettingsForm; no application exception was logged.
Relaunched the portable EXE as the actual user with -WindowStyle Normal. Use a
normal interactive launch for this tray app's manual tests. Through Computer Use,
observed its real tray menu with Stop disabled while idle. The user confirmed
that Settings now opens after the normal launch. Real game behavior is still
pending. No user settings/startup values were changed during these checks.

Added click timing settings and made the tray Stop command unavailable while idle.
The settings label now explicitly identifies the stop hotkey. Advanced settings
expose inclusive from/to ranges for reaction, button hold, cursor return and retry
delays, with a reset button and English/Russian guidance. Equal endpoints are
fixed; different endpoints randomize each attempt. Initial defaults were fixed
at 0/30/30/125 ms; the later range change is recorded above.
Ranges are capped at 10,000 ms; hold/retry require at least 1 ms. Settings persist
alongside the existing shortcuts/offset; absent or invalid ranges default
individually without losing valid settings or legacy migration.

Reaction waiting continues fresh screen checks, without moving the cursor.
Unavailable/missing cards, focus loss, held selection gestures and banner dragging
discard the pending delay. Cancellation still releases a held button and restores
the cursor. The banner has a distinct waiting-to-click status during this delay.
Retry timing still starts at button release; a new opening bypasses that cooldown.

Checks for this change: classic xUnit 59 passed; Store xUnit 64 passed. Added
regressions for delayed availability rechecks, focus/gesture/missing-card/drag
cancellation, custom hold/return/retry timing, inclusive random endpoints, settings
round-trip and invalid-range fallback/rejection. An ignored STA WinForms harness
rendered and inspected English/Russian settings, and exercised expansion, saving
ranges and resetting defaults without writing actual user settings or startup.
The root portable build passed and refreshed publish/win-x64/WardogsSlotSpot.exe.
Store restore and portable publish reported NU1900 because sandbox networking
blocked vulnerability metadata; compilation and tests succeeded. Reviewed diffs
and relative Markdown links. Real-game/manual tray interaction remains pending.
Existing MSIX/MSI/Store ZIP outputs were not regenerated for this application
change; rebuild matching release outputs before distribution.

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
