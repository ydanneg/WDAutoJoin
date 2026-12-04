# Wardogs Clicker (Windows)

## Pick a card and wait

1. Run `WardogsClicker.exe` and open the game's faction selection screen.
2. Hold **Ctrl+Alt and left-click anywhere inside the desired team card**.
   Black space, the emblem, and the player count all work, even when the team
   is unavailable. The clicker identifies the blue/red/green card row and
   starts watching immediately. Release the keys and mouse button.
3. A colored **waiting banner above the cards** and the colored tray icon
   indicate that monitoring is active. No separate calibration or start
   hotkey is needed.

The clicker measures the colored emblem area instead of the clicked pixel.
After three consecutive available frames, it clicks the emblem once and stops.
When the cards disappear, clicking pauses and the banner shows a countdown.
Monitoring resumes if the cards return within ten seconds; it stops if they
remain absent for ten continuous seconds. Each return resets that timeout
and requires three fresh available frames before clicking. It also stops
when the game loses focus or the window changes size.
**Ctrl+Alt+F10** or the tray's Stop item stops it manually.
Select a card again to restart. The tray settings let you change the modifier
and stop shortcut. Keep the game visible and active while waiting.

Detection expects the three faction cards shown side by side, in blue, red,
green order. It scales with their spacing and does not rely on fixed screen
coordinates. It needs recognizable colored emblems; a completely obscured or
black screen cannot be detected. Use borderless/windowed mode if Windows screen
capture or the status banner does not work in exclusive fullscreen. A
selection click is still delivered to the game, so an already available card
may be selected by that initial click.

The older F7/F8/F9 pixel calibration shortcuts remain available as a manual
fallback. `WardogsClicker.ahk` is a separate legacy implementation and does not
include automatic card detection.

## Build on your Windows PC

Install Python 3.12 with its launcher, then run `build.bat` from this folder.
The script installs `requirements.txt` and PyInstaller, then creates
`dist\WardogsClicker.exe`. Close any previously running clicker before starting
the rebuilt executable. Settings and logs are in `%APPDATA%\WardogsClicker`.

## Portable tests

With Pillow installed, run `python -B -m unittest -v test_card_detection`.
These tests exercise synthetic faction dialogs at several scales, selection
on blank portions of cards, hover backgrounds, availability transitions and
disappearing menus. They do not validate native Windows hooks, capture,
overlays, or behavior inside the actual game.
