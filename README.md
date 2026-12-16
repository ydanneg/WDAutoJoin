# WARDOGS SlotSpot (Windows)

Auto-join your chosen faction when a slot opens.

The interface supports **English** and **Russian**. It follows the current user's
Windows display language at launch: Russian for Russian UI languages, English
for all other languages or if language detection is unavailable. This applies to
the tray menu, banner, team names, settings, notifications, and app errors.

## Install on Windows

Download and run the 64-bit `WardogsSlotSpot.msi` from
[GitHub Releases](https://github.com/ydanneg/WDAutoJoin/releases). It installs
for the current user without needing administrator rights. On the first setup
screen, choose whether to **Launch WARDOGS SlotSpot after setup** and **Start
WARDOGS SlotSpot at Windows sign-in**. Both are checked on a clean install; on an
upgrade, the sign-in checkbox reflects your existing choice. You can change
sign-in startup later in the tray's **Settings** or under **Windows Settings →
Apps → Startup**.

WARDOGS SlotSpot runs in the notification area near the clock, not in a main window.
You can also open it from Start. Launching the app does not start monitoring
the game. Close it from its tray icon before upgrading or uninstalling it.

The MSI and standalone `WardogsSlotSpot.exe` both include the .NET runtime. You don't
need to install Python or .NET to run either release. If you use the standalone
EXE, enable startup from the tray settings once to register it with Windows.

## Pick a card and wait

1. Run `WardogsSlotSpot.exe` and open the game's faction selection screen.
2. Hold **Ctrl+Alt and left-click anywhere inside the desired team card**.
   Black space, the emblem, and the player count all work, even when the team
   is unavailable. WARDOGS SlotSpot identifies the blue/red/green card row and
   starts watching immediately. That exact point is remembered for automatic
   clicks until you select a card again. Release the keys and mouse button.
3. A colored **waiting banner centered below the cards** and the colored tray icon
   indicate that monitoring is active. No separate calibration or start
   hotkey is needed.

The banner shows the number of automatic join clicks made for the selected team,
for example **Green · waiting (3)** or **Зелёная · ожидание (3)**. The counter resets
to zero whenever you select a card to start monitoring again. Pausing while
another app has focus preserves the current count.

Drag the banner with the left mouse button to place it anywhere on your screens.
Its position is saved automatically and follows the game window, including after
restarting WARDOGS SlotSpot. Clicking is paused during a drag.

WARDOGS SlotSpot measures the colored emblem area instead of the clicked pixel.
Detection uses differences between color channels, allowing brightness offsets
and contrast or gamma changes without depending on exact RGB colors. It separates
the emblem from the hover fill when checking whether a card is available. Filters
that erase the emblem's color or crush it to black can still prevent detection.
Automatic clicks use the point you selected, relative to the game window, so the
point follows the window if it moves. Each new start replaces the remembered point.
If the selected card is already available, it clicks that point as soon as you
release the keys and mouse button, after confirming the card is still available.
It reacts to the first captured frame showing the selected card as available,
including brief openings. Screen checks are scheduled 10 ms apart, plus capture,
processing, and Windows scheduling time. The cursor moves to the remembered
point and the left button is pressed in that same callback, with no extra
confirmation or cursor-settling delay.
The button is held for 30 ms, and the cursor is restored 30 ms after release.
The banner briefly hides during the click and returns with the updated attempt
count. Sending a click does not stop monitoring: if the card stays available,
WARDOGS SlotSpot retries on the first available capture after a 125 ms cooldown.
A new opening bypasses the previous attempt's cooldown. Repeat frequency also
depends on capture and processing time.
It does not treat sending input as a successful join.
When the cards disappear, clicking pauses and the banner shows a countdown.
Monitoring resumes if the cards return within ten seconds; it stops if they
remain absent for ten continuous seconds. Each return resets that timeout
and uses the first fresh available frame for clicking. Opening the Windows
menu, showing the desktop, minimizing, or switching to another app pauses waiting
and hides the banner. The selected card is remembered without a timeout while
paused; no clicks are sent until you return to the game. Returning uses the first
fresh available frame and gives missing cards a new ten-second timeout.
Monitoring stops if the game window closes or changes size.
**Ctrl+Alt+F10** or the tray's Stop item stops it manually.
Select a card again to restart. The tray settings let you change the modifier
and stop shortcut. Keep the game visible and active for automatic clicking.

Detection expects the three faction cards shown side by side, in blue, red,
green order. It scales with their spacing and does not rely on fixed screen
coordinates. It needs recognizable colored emblems; a completely obscured or
black screen cannot be detected. Use borderless/windowed mode if Windows screen
capture or the status banner does not work in exclusive fullscreen. A
selection click is still delivered to the game, so an already available card
may be selected by that initial click.

## Build on your Windows PC

Install the **.NET 10 SDK**. To build only the 64-bit portable executable, run
`powershell -NoProfile -ExecutionPolicy Bypass -File scripts/build.ps1`.

To build the MSI too, install the .NET 8 runtime for WiX, then run:

```powershell
dotnet tool install --global wix --version 6.0.2
wix extension add WixToolset.UI.wixext/6.0.2
.\build.bat
```

The build writes `dist\WardogsSlotSpot.exe` and, when requested, `dist\WardogsSlotSpot.msi`.
Close any running instance before testing a rebuilt executable. Settings and
logs are stored in `%APPDATA%\WardogsSlotSpot`. On first launch, the app carries
over shortcuts and banner position from `%APPDATA%\WDAutoJoin` or, if absent,
`%APPDATA%\WardogsClicker`. The MSI upgrades existing WDAutoJoin installations.

The build embeds the version from the current Git tag in the executable's Windows
file and product metadata. Untagged local builds use `0.0.0`. To build a specific
version locally, run `build.bat v0.0.1`.

### Build-time configuration

Edit [BuildConfig.cs](src/WardogsSlotSpot/BuildConfig.cs), then rebuild with
`build.bat` or the PowerShell script. For example:

```csharp
internal const int ButtonHoldMs = 30;
internal const int MoveSettleMs = 0;
internal const int AvailableFrames = 1;
internal const int RetryDelayMs = 125;
internal const int PollIntervalMs = 10;
```

The same file contains cursor settling times, the missing-card timeout,
color-strength thresholds, banner dimensions, team colors, and shortcut choices.
Durations use milliseconds except `DisappearTimeoutSeconds`; frame counts and
scheduling intervals must be positive integers. Rebuild after making changes.
Saved shortcuts and banner positions still take precedence over their defaults.

## GitHub releases

Push a new version tag to publish a release:

```sh
git tag v0.0.10
git push origin main
git push origin v0.0.10
```

The GitHub Actions workflow runs the tests on Windows and publishes the 64-bit
MSI alongside the portable executable. Both use the version from the tag.
Tags use `vMAJOR.MINOR.PATCH` (up to `255.255.65535` for Windows Installer).

## Development

The solution contains a .NET 10 WinForms app and an xUnit test project:

```text
src/WardogsSlotSpot/        Windows tray app, screen capture, and click handling
tests/WardogsSlotSpot.Tests/ Unit and regression tests
tests/fixtures/        Original game screenshots
scripts/build.ps1      Versioned executable and MSI build
installer/             WiX installer definition
```

From the repository root on Windows:

```powershell
dotnet run --project src/WardogsSlotSpot
dotnet test -c Release
```

The tests cover synthetic dialogs, real screenshots at several scales, effects
of brightness/contrast/gamma filters, click timing, focus changes, and settings
migration. The monitoring tests simulate Windows input and do not click in the
game. Native hooks, live screen capture, and in-game behavior still need a
manual game check.
