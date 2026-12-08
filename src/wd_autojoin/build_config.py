"""Application defaults embedded in each build. Edit this file, then rebuild.

Durations use milliseconds unless the name explicitly says SECONDS.
Saved user shortcuts take precedence over their defaults.
"""

# UI scheduling: positive integer milliseconds between callbacks.
POLL_INTERVAL_MS = 10
COMMAND_INTERVAL_MS = 10

# Join click: cursor settling, button-down duration, and settling after release.
MOVE_SETTLE_MS = 0  # Press in the detection callback immediately after moving.
BUTTON_HOLD_MS = 30
RELEASE_SETTLE_MS = 30

# Monitoring: retry delay starts when the button is released.
RETRY_DELAY_MS = 125
DISAPPEAR_TIMEOUT_SECONDS = 10.0
AVAILABLE_FRAMES = 1  # React to the first available sample.
AVAILABLE_LEVELS = (80, 95, 90)  # Blue, red, green emblem channel-spread thresholds.

# Banner, team colors, and shortcut choices.
BANNER_SIZE = (320, 30)
BRIGHT = ((74, 173, 226), (242, 74, 55), (27, 210, 76))
STOP_KEYS = ("Ctrl+Alt+F10", "Ctrl+Alt+F11", "Ctrl+Alt+F12",
             "Ctrl+Shift+F11", "Ctrl+Shift+F12")
SELECTION_KEYS = ("Ctrl+Alt", "Ctrl+Shift", "Alt+Shift")
