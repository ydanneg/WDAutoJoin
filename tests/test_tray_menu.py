import sys
import unittest
from unittest.mock import Mock, patch

from wd_autojoin.tray_menu import create_tray_icon, popup_anchor


class TrayMenuPlacementTests(unittest.TestCase):
    def test_popup_opens_into_work_area_from_each_taskbar_edge(self):
        monitor = (-1920, -100, 0, 980)
        for work, cursor, expected in (
            ((-1920, -100, 0, 940), (-20, 968), (-20, 940, True, True)),
            ((-1920, -60, 0, 980), (-20, -80), (-20, -60, True, False)),
            ((-1880, -100, 0, 980), (-1900, 940), (-1880, 940, False, True)),
            ((-1920, -100, -40, 980), (-15, 10), (-40, 10, True, False)),
        ):
            with self.subTest(work=work):
                self.assertEqual(popup_anchor(cursor, {"Monitor": monitor, "Work": work}), expected)

    def test_visible_auto_hide_taskbar_is_excluded_even_with_full_work_area(self):
        monitor = (0, 0, 1920, 1080)
        info = {"Monitor": monitor, "Work": monitor}
        self.assertEqual(popup_anchor((1900, 1060), info, (0, 1040, 1920, 1080)),
                         (1900, 1040, True, True))
        self.assertEqual(popup_anchor((1900, 100), info, (1880, 0, 1920, 1080)),
                         (1880, 100, True, False))

    def test_popup_anchor_in_overflow_flyout_stays_at_cursor(self):
        info = {"Monitor": (0, 0, 1920, 1080), "Work": (0, 0, 1920, 1040)}
        self.assertEqual(popup_anchor((1860, 980), info), (1860, 980, True, True))

    @unittest.skipUnless(sys.platform == "win32", "Requires the Windows tray backend")
    def test_right_click_uses_pystray_menu_window_for_native_rendering(self):
        import win32api
        import win32con
        import win32gui
        from pystray._util import win32

        icon = create_tray_icon("WDAutoJoinTest")
        self.addCleanup(icon._unregister_class, icon._atom)
        icon._hwnd = 101
        icon._menu_hwnd = 202
        callback = Mock()
        icon._menu_handle = (303, [callback])
        with (
            patch.object(win32api, "GetCursorPos", return_value=(1900, 1060)),
            patch.object(win32api, "MonitorFromPoint", return_value=1),
            patch.object(win32api, "GetMonitorInfo", return_value={"Work": (0, 0, 1920, 1040)}),
            patch.object(win32gui, "WindowFromPoint", return_value=0),
            patch.object(win32, "SetForegroundWindow") as foreground,
            patch.object(win32, "TrackPopupMenuEx", return_value=1) as track,
        ):
            icon._message_handlers[win32.WM_NOTIFY](0, win32con.WM_RBUTTONUP)

        foreground.assert_called_once_with(icon._hwnd)
        flags = win32con.TPM_RETURNCMD | win32con.TPM_RIGHTALIGN | win32con.TPM_BOTTOMALIGN
        track.assert_called_once_with(303, flags, 1900, 1040, icon._menu_hwnd, None)
        callback.assert_called_once_with(icon)
