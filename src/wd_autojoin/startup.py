"""Share the current user's Startup Apps setting with Windows."""
from pathlib import Path
import struct
import sys
import time


# The MSI uses these same registry values to register the installed executable.
NAME = "WDAutoJoin"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
APPROVAL_KEY = r"Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\Run"
FILETIME_EPOCH = 116444736000000000


def read_value(path):
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path) as key:
            return winreg.QueryValueEx(key, NAME)[0]
    except FileNotFoundError:
        return None


def startup_enabled():
    if not read_value(RUN_KEY):
        return False
    approval = read_value(APPROVAL_KEY)
    # Explorer stores a DWORD state and an eight-byte disable timestamp.
    # Its enabled states (2/6) have the low bit clear; disabled states (3/7) set it.
    return not (isinstance(approval, bytes) and len(approval) == 12 and approval[0] & 1)


def startup_command():
    executable = Path(sys.executable)
    if getattr(sys, "frozen", False):
        return f'"{executable}"'
    return f'"{executable.with_name("pythonw.exe")}" -m wd_autojoin'


def set_startup_enabled(enabled):
    import winreg

    registered = read_value(RUN_KEY)
    if not registered and not enabled:
        return
    # Keep the Run registration when disabling so Settings can re-enable it.
    timestamp = 0 if enabled else time.time_ns() // 100 + FILETIME_EPOCH
    approval = struct.pack("<IQ", 2 if enabled else 3, timestamp)
    with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, APPROVAL_KEY, 0, winreg.KEY_SET_VALUE) as key:
        winreg.SetValueEx(key, NAME, 0, winreg.REG_BINARY, approval)
    if not registered:
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
            winreg.SetValueEx(key, NAME, 0, winreg.REG_SZ, startup_command())
