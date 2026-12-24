# Certification notes draft

## What the application does

WARDOGS SlotSpot is an independent desktop companion utility for WARDOGS. It
recognizes the faction-selection cards in screen captures and sends a mouse click
to the point explicitly selected by the user when that card becomes available.
The game is a separate prerequisite and is not included in the package.
No account, subscription or service credentials are required by the utility.

## Why runFullTrust is required

This is a .NET WinForms desktop tray application. It needs desktop screen capture,
a non-activating status overlay, global keyboard/mouse hooks for the user's
selection/stop shortcuts, and Windows SendInput for user-configured join-click
attempts. It uses the manifest-declared StartupTask only when the user enables
sign-in startup. It does not need administrator privileges, inject into the game,
modify game files, or use a network service.

## Test instructions

1. Install the package and launch **WARDOGS SlotSpot** from Start. It runs in the
   notification area near the clock; expand hidden tray icons if necessary.
   No game monitoring or automatic clicking begins on launch.
2. Right-click its paw icon and select **Settings…**. Check that the selection
   modifier, stop shortcut and sign-in startup control are available. Startup
   is initially disabled. Save closes Settings. The Russian interface is used
   when Windows' UI language is Russian; other UI languages use English.
   With monitoring inactive, **Stop** in the tray menu is disabled. Expand
   **Advanced settings** to review delay ranges (milliseconds): before click
   0–180, hold 30–90, cursor return 30–120, retry 125–500. Different endpoints
   randomize that delay on each attempt. Verify edited ranges survive Save and
   reopening Settings; **Reset delays** restores the defaults before saving.
3. Install and launch WARDOGS separately, at the same privilege level as the
   utility. Open the faction-selection screen in borderless/windowed mode.
4. Hold **Ctrl+Alt** and left-click inside the desired blue/red/green faction
   card. Release the keys and mouse button. A colored status banner appears and
   the tray icon changes color. If the card is available, clicking can start
   after releasing the selection gesture and waiting for the configured reaction delay.
5. When the card is available, observe an automatic click attempt and an updated
   attempt counter. Successful joining depends on the game and available slots.
6. Switch away from the game: monitoring pauses and the banner hides. Return to
   the game to resume. To stop, hold **Ctrl+Alt** and left-click outside the cards
   within the game window, press **Ctrl+Alt+F10**, or select **Stop** in the tray
   menu. Changing window size also stops monitoring. Opening the utility's
   Settings stops monitoring.
7. Drag the status banner during monitoring to change its saved position.
   With a nonzero before-click delay, verify a card that becomes unavailable
   during the delay is not clicked, and switching away cancels the pending delay.
   Restore default delays after this check.
8. Enable sign-in startup from Settings. Disable it in Windows **Apps → Startup**
   and confirm the app does not override the Windows choice. A disabled control
   explains that startup is controlled by Windows Settings or an administrator.
9. Select **Exit** from the tray menu to close the utility.

Without the game, launch, tray menu, Settings, startup controls and Exit can be
tested. Recognition and join-click behavior require the real faction screen.
Do not use synthetic screenshots as a substitute for the final in-game check.

## Before copying these notes to Partner Center

Replace this draft with the exact package version tested. Include any necessary
game access instructions you are authorized to share, the public support contact and saved
privacy policy text or URL, and the final WACK result. Do not claim certification tests
or live game checks passed until they have actually been run.
