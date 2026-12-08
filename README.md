# WDAutoJoin (Windows)

The interface supports **English** and **Russian**. It follows the current user's
Windows display language at launch: Russian for Russian UI languages, English
for all other languages or if language detection is unavailable. This applies to
the tray menu, banner, team names, shortcut settings, notifications, and app errors.

## Pick a card and wait

1. Run `WDAutoJoin.exe` and open the game's faction selection screen.
2. Hold **Ctrl+Alt and left-click anywhere inside the desired team card**.
   Black space, the emblem, and the player count all work, even when the team
   is unavailable. WDAutoJoin identifies the blue/red/green card row and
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
restarting WDAutoJoin. Clicking is paused during a drag.

WDAutoJoin measures the colored emblem area instead of the clicked pixel.
Detection uses differences between color channels, allowing brightness offsets
and contrast or gamma changes without depending on exact RGB colors. It separates
the emblem from the hover fill when checking whether a card is available. Filters
that erase the emblem's color or crush it to black can still prevent detection.
Automatic clicks use the point you selected, relative to the game window, so the
point follows the window if it moves. Each new start replaces the remembered point.
If the selected card is already available, it clicks that point as soon as you
release the keys and mouse button, after confirming the card is still available.
It reacts to the first captured frame showing the selected card as available,
including brief openings. Screen checks run every 10 ms plus capture/processing
time. The cursor moves to the remembered point and the left button is pressed in
that same callback, with no extra confirmation or cursor-settling delay.
The button is held for 30 ms, and the cursor is restored 30 ms after release.
The banner briefly hides during the click and returns with the updated attempt
count. Sending a click does not stop monitoring: if the card stays available,
WDAutoJoin retries on the first available capture after a 125 ms cooldown.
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

Install Python 3.12 with its launcher, then run `build.bat` from this folder.
The script installs the project and its build dependencies from `pyproject.toml`, then creates
`dist\WDAutoJoin.exe`. Close any previously running instance before starting
the rebuilt executable. Settings and logs are in `%APPDATA%\WDAutoJoin`.
Existing settings from `%APPDATA%\WardogsClicker` are copied automatically on
first launch, preserving your shortcuts and banner position.

The build embeds the version from the current Git tag in the executable's Windows
file and product metadata. Untagged local builds use `0.0.0`. To build a specific
version locally, run `build.bat v0.0.1`.

### Build-time configuration

Edit `src/wd_autojoin/build_config.py`, then rebuild with `build.bat` or
`python scripts/build.py`. For example:

```python
BUTTON_HOLD_MS = 30
MOVE_SETTLE_MS = 0
AVAILABLE_FRAMES = 1
RETRY_DELAY_MS = 125
POLL_INTERVAL_MS = 10
```

The same file contains cursor settling times, the command-processing interval,
the missing-card timeout, availability confirmation count and color-strength
thresholds, banner dimensions, team colors, and shortcut choices. Durations use
milliseconds except `DISAPPEAR_TIMEOUT_SECONDS`; frame counts and scheduling
intervals must be positive integers. The values are embedded into the executable,
so rebuild after every configuration change. Running from Python uses the updated
values on the next launch. Saved shortcuts and banner positions still take
precedence over their defaults. The timings described above are the defaults.

## GitHub releases

Push a version tag such as `v0.0.1` to publish a release:

```sh
git tag v0.0.1
git push origin main
git push origin v0.0.1
```

The GitHub Actions workflow runs the tests on Windows, builds a 64-bit executable
with the tag's version, and creates a release with `WDAutoJoin.exe` attached.
Tags use `vMAJOR.MINOR.PATCH`; the first release is `v0.0.1`.
Download the executable from the repository's
[Releases page](https://github.com/ydanneg/WDAutoJoin/releases).

## Development

The project uses a `src` layout to keep application code separate from tests and
build tools:

```text
src/wd_autojoin/       Application package
    __main__.py       Python module entry point
    app.py            Windows UI, tray, and runtime loop
    build_config.py   Build-time timing, detection, and UI defaults
    card_detection.py Faction card detection and monitoring
    join_click.py     Non-blocking Windows click handling
    localization.py   English/Russian text and Windows display-language detection
tests/                Unit and regression tests, helpers, and screenshot fixtures
scripts/build.py      Versioned Windows executable build
pyproject.toml        Package metadata and dependencies
```

Create a virtual environment and install the project in editable mode:

```sh
python -m venv .venv
.venv\Scripts\activate
python -m pip install -e ".[build]"
```

On Windows, run `python -m wd_autojoin` or the installed `wd-autojoin` command.
PyInstaller is an optional build dependency, separate from the app's runtime
dependencies. `requirements.txt` remains a shortcut for the same editable install.
The package's development version is `0.0.0`; executable release versions continue
to come from Git tags.

## Portable tests

After installing the project as above, run `python -B -m unittest discover -v`.
These tests exercise synthetic faction dialogs at several scales, selection
on blank portions of cards, hover backgrounds, availability transitions and
disappearing menus, click timing and cancellation, and the app loop with simulated
Windows input. Cropped real screenshots in `tests/fixtures/faction_cards` also
check all three teams at four scales, every pair of captured states, transient
availability, and actual app-loop click decisions with simulated input.
Filtered copies of the captures also cover brightness, contrast, gamma, clipping,
and transitions between unavailable and available cards.
Run just these regressions with
`python -B -m unittest -v tests.test_real_screenshots tests.test_runtime`.
These tests do not validate native Windows hooks, capture, overlays, or behavior
inside the actual game.
