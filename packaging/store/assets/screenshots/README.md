# Real application captures

## Cropped copies for Store

Use the PNG copies below for the Store, retaining the original JPEGs separately:

| Capture | Store copy |
| --- | --- |
| English game and app | [1408 x 864 PNG](en-us/upload/faction-waiting-green-1408x864.png) |
| Russian game, English app | [1408 x 864 PNG](upload/faction-waiting-green-1408x864.png) |

Both copies retain only the faction dialog, actual waiting banner and a small
margin of original background. The native crop is 704 x 432 at source coordinates
(928, 526). For the Store copy, each decoded original pixel is repeated as an
identical 2 x 2 block, producing 1408 x 864 without smoothing, retouching or
generation. This meets Microsoft's desktop screenshot size/format requirements:
[PNG, at least 1366 x 768, at most 50 MB](https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/screenshots-and-images).
Review/certification and localization remain separate from these file checks.

[crops.json](crops.json) records source/output SHA-256 hashes, crop coordinates,
dimensions and processing method. [Prepare-StoreScreenshots.ps1](../../../../tools/Prepare-StoreScreenshots.ps1)
recreates both copies, verifies every saved pixel against the decoded original,
and checks that both original JPEG hashes remain unchanged. The native crops
are [English](en-us/cropped/faction-waiting-green-704x432.png) and
[Russian game](cropped/faction-waiting-green-704x432.png).

Earlier imagegen previews changed UI details and are not selected for Store use.
Only the deterministic crops linked above are the upload candidates.

## Originals and provenance

[English faction waiting, green (2560 x 1440)](en-us/faction-waiting-green-2560x1440.jpg)
is the fully English game/app capture, with `SELECT FACTION` above the cards and
the actual `Green · waiting (0) · Ctrl+Alt+F10` banner beneath them.
It is the English capture source. Captured on December 24, 2026 as an original
JPEG, with no crop, resize, compositing or visual edit.

SHA-256: `3D4246470CAFB8786EB8AF65D5E6D5046016D6913CF75AC1FEF1F134B507B24B`.

[Faction waiting, green (2560 x 1440)](faction-waiting-green-2560x1440.jpg)
is an original JPEG captured on December 24, 2026 from the running game and
WARDOGS SlotSpot. It shows the actual `Green · waiting (0) · Ctrl+Alt+F10`
banner beneath the faction cards. The app is in English; the game is in Russian.
No banner was composited, and no crop, resize or visual edit was applied.

SHA-256: `C5B351D76F25D46F9BE8093F275C412DC28DA66FB08101C7F707A18D5F133F76`.

The portable 1.0.0 build was launched explicitly with `--capture-banner` for
each session, allowing the real overlay into the capture. After each capture, monitoring
was stopped and the app relaunched without the flag. The flag is not persisted.

These are candidates for Store review, not a complete localized screenshot set.
Settings captures and a fully Russian game/app capture are still pending. These
originals and crops are not part of the existing version-bound Store ZIP and
have not been uploaded to Partner Center.
