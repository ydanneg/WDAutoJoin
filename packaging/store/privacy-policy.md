# WARDOGS SlotSpot privacy policy

Last updated: December 24, 2026

WARDOGS SlotSpot processes information on your Windows computer to recognize
faction cards and send the join clicks you request. The application does not send
screen images, keyboard or mouse events, settings, or logs to its developer or
to a remote service. It has no accounts, advertising, analytics or telemetry.

## Screen and input processing

While the application is running, Windows keyboard and mouse hooks recognize
the configured selection gesture and stop shortcut. The application does not
record typed text or save a history of keyboard or mouse activity.

When you use the selection gesture, the application captures the active window
at the selected point and looks for faction cards. During monitoring, it captures
the card region to detect availability. Images are processed in memory and are
not saved to disk or uploaded. Monitoring pauses when another application has
focus. Use the stop shortcut or tray menu to end monitoring, or Exit to close
the application and remove its input hooks.

## Locally stored information

The application saves your shortcut choices, banner position and click-delay
ranges (before clicking, button hold, cursor return and retry) in `settings.json`.
It can copy these settings from earlier WDAutoJoin or
WardogsClicker installations. Errors can be written to `wardogsslotspot.log`;
exception details may contain local file paths and technical environment details.
The app does not upload these files automatically.

The classic version uses `%APPDATA%\WardogsSlotSpot`. Windows may redirect these
files to the application's per-user package storage for the Microsoft Store
version. Where Windows does not redirect this location, the Store and classic
versions may share the same settings and logs. Windows also stores your sign-in startup preference when you choose to
enable or disable that feature.

You can remove the app's settings and logs from local storage after closing it.
Review logs before sharing them in a public support request. Copies you make or
share yourself are under your control.

## Microsoft Store and support services

Microsoft may process installation, purchase, update and diagnostic information
under its own privacy policies. If you visit the project website or submit a
support issue on GitHub, GitHub processes that interaction under its own policies.
Information you deliberately include in a public issue can be visible to others.

## Contact and changes

For questions about this application's data handling, contact the maintainer
through the [project issue tracker](https://github.com/ydanneg/WDAutoJoin/issues).
Do not include sensitive information in a public issue.

This policy will be updated if the application's data handling changes.
