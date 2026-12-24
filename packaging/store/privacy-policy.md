# WARDOGS SlotSpot Privacy Policy

Last updated: December 25, 2026

WARDOGS SlotSpot is a Windows desktop application published by Synebot. It
recognizes faction cards on your screen and sends automatic join-click attempts
for a faction you select. This policy explains what information the application
processes, what remains on your device, and how to contact us.

## Screen images and faction monitoring

When you use the configured selection gesture, the application captures the
active window at your selected point and looks for the faction cards. During
monitoring, it captures the card region to determine whether a slot is available.
It also uses the window's position, size and focus state so monitoring can follow
the game window and pause when you switch to another application.

Screen images are processed locally in your device's memory. The application
does not save screenshots or video recordings, upload screen images, or send
recognized screen content to Synebot or another service. The initial capture
can include other content visible in the selected window. Use the selection
gesture only in the window you intend to monitor.

Launching the application does not start faction monitoring. You must select a
card to begin. Monitoring pauses when another application has focus. Opening
the app's Settings stops monitoring.

## Keyboard and mouse input

While the application is running, it uses Windows keyboard and mouse hooks to
recognize your selection gesture and stop shortcut. These hooks operate across
applications so the shortcuts can work without opening a main application window.
The app checks key and button states and the selection click's position; it does
not record typed text or save a history of keyboard or mouse activity.

The selected click point and current monitoring state are used locally to send
the join-click attempts you requested. The application does not send input events
to the developer, access your game-account credentials, or require a game-account
login within the utility.

## Information stored on your device

The application saves preferences in `settings.json`, including:

- The faction-selection modifier and stop shortcut.
- The status banner's position relative to the monitored window.
- Click-delay ranges for reaction, button hold, cursor return and retry.

The application reads your Windows display language to choose its interface
language. Optional sign-in startup is managed through Windows startup controls;
the classic edition can also store its executable path in the current user's
startup registration. Windows stores the startup preference separately from
the application's settings file.

Errors can be appended to `wardogsslotspot.log`. Log entries include their date
and time and exception details, which may contain local file paths and technical
information about your environment. The app does not automatically upload logs.

The classic edition uses `%APPDATA%\WardogsSlotSpot`. Windows may redirect this
location to per-user package storage for the Microsoft Store edition. Where
Windows does not redirect it, the Store and classic editions may share settings
and logs. If a current settings file is absent, the app can copy preferences from
an earlier WDAutoJoin or WardogsClicker installation. Copying does not remove
the earlier settings file.

## Your controls and local data retention

Use the configured stop shortcut, the tray's Stop command, or the selection
gesture outside the cards to end monitoring. Stopping monitoring leaves the app
and its shortcut hooks running in the notification area. To close the app and
remove its input hooks, choose Exit from its tray menu. You can manage optional
sign-in startup in the app's Settings or Windows startup settings.

Saved preferences and error logs remain on your device until changed or removed.
After exiting the application, you can delete its settings and logs from the
storage location described above. Removing the settings file causes defaults
to be used or legacy settings to be copied again on a later launch if available.

Uninstalling or resetting a Store package may remove its package-specific data,
but it should not be relied on to remove shared classic-edition files, older
settings folders, or copies retained in backups. Files you copy or share yourself
and backups managed by Windows or other software are under their own controls.

## Accounts, transmission and other services

WARDOGS SlotSpot requires no application account and includes no advertising,
analytics, telemetry-upload or cloud-sync feature. It does not transmit screen
images, input history, saved preferences or error logs to Synebot. We do not
sell the information processed locally by the application or share it with
advertisers.

Windows, Microsoft Store and the game may independently process information
under their own settings and privacy policies, such as installation, update,
account or diagnostic information. This policy covers WARDOGS SlotSpot's
processing and does not replace those services' policies.

## Support and privacy enquiries

Contact [wardogsslotspot@synebot.com](mailto:wardogsslotspot@synebot.com) for
application support, privacy questions, or requests concerning information you
have sent us.

If you contact us by email, we receive your email address and the message,
attachments and other information you choose to provide, and use them to respond
to and handle your enquiry. Correspondence is handled through the email services
used by you and us. This voluntary correspondence is separate from the app's
local screen and input processing.

Send only information needed for your request. Review logs and screenshots
before attaching them, and remove unrelated personal information. Do not send
passwords, account credentials or other secrets. You can use the same contact
address to ask about information you previously sent or request its deletion.

## Changes to this policy

We may update this policy if the app's features or data handling change. Updates
will be reflected in the date at the top of this policy.
