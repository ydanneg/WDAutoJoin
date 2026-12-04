"""Application defaults embedded in each build. Edit this file, then rebuild.

Durations use milliseconds unless the name explicitly says SECONDS.
Saved user shortcuts take precedence over their defaults.
"""

# UI scheduling: positive integer milliseconds between callbacks.
POLL_INTERVAL_MS = 20
COMMAND_INTERVAL_MS = 20

# Join click: cursor settling, button-down duration, and settling after release.
MOVE_SETTLE_MS = 60
BUTTON_HOLD_MS = 60
RELEASE_SETTLE_MS = 60

# Monitoring: retry delay starts when the button is released.
RETRY_DELAY_MS = 250
DISAPPEAR_TIMEOUT_SECONDS = 10.0
AVAILABLE_FRAMES = 3  # Consecutive available samples required before clicking.
AVAILABLE_LEVELS = (150, 156, 132)  # Blue, red, green emblem brightness thresholds.

# Banner, team colors, and shortcut choices.
BANNER_SIZE = (320, 30)
TEAMS = ("Синяя", "Красная", "Зелёная")
BRIGHT = ((74, 173, 226), (242, 74, 55), (27, 210, 76))
STOP_KEYS = ("Ctrl+Alt+F10", "Ctrl+Alt+F11", "Ctrl+Alt+F12",
             "Ctrl+Shift+F11", "Ctrl+Shift+F12")
SELECTION_KEYS = ("Ctrl+Alt", "Ctrl+Shift", "Alt+Shift")
