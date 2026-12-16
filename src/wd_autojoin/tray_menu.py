"""Keep the Windows tray context menu clear of the taskbar."""


def popup_anchor(cursor, monitor_info, taskbar=None):
    x, y = cursor
    left, top, right, bottom = monitor_info["Work"]
    if taskbar is not None:
        # Auto-hidden taskbars can be visible without reducing the work area.
        tl, tt, tr, tb = taskbar
        ml, mt, mr, mb = monitor_info["Monitor"]
        if tr - tl >= tb - tt:
            if tt + tb < mt + mb:
                top = max(top, tb)
            else:
                bottom = min(bottom, tt)
        elif tl + tr < ml + mr:
            left = max(left, tr)
        else:
            right = min(right, tl)

    x = min(max(x, left), right)
    y = min(max(y, top), bottom)
    return x, y, 2 * x >= left + right, 2 * y >= top + bottom


def create_tray_icon(*args):
    import pywintypes
    import win32api
    import win32con
    import win32gui
    from pystray import Icon
    from pystray._util import win32

    def taskbar_at(cursor):
        # Hit-test instead of assuming the notification area is on the primary monitor.
        try:
            window = win32gui.WindowFromPoint(cursor)
            if window:
                root = win32gui.GetAncestor(window, win32con.GA_ROOT)
                if root and win32gui.GetClassName(root) in ("Shell_TrayWnd", "Shell_SecondaryTrayWnd"):
                    return win32gui.GetWindowRect(root)
        except pywintypes.error:
            # Explorer can replace the taskbar window between these queries.
            pass
        return None

    class TrayIcon(Icon):
        def _on_notify(self, wparam, lparam):
            if lparam != win32con.WM_RBUTTONUP or not self._menu_handle:
                return super()._on_notify(wparam, lparam)

            cursor = win32api.GetCursorPos()
            monitor = win32api.MonitorFromPoint(cursor, win32con.MONITOR_DEFAULTTONEAREST)
            x, y, align_right, align_bottom = popup_anchor(
                cursor, win32api.GetMonitorInfo(monitor), taskbar_at(cursor),
            )
            flags = win32con.TPM_RETURNCMD
            flags |= win32con.TPM_RIGHTALIGN if align_right else win32con.TPM_LEFTALIGN
            flags |= win32con.TPM_BOTTOMALIGN if align_bottom else win32con.TPM_TOPALIGN

            # pystray's icon window handles tray callbacks; its separate menu
            # window uses DefWindowProc for native menu messages.
            win32.SetForegroundWindow(self._hwnd)
            menu, callbacks = self._menu_handle
            index = win32.TrackPopupMenuEx(menu, flags, x, y, self._menu_hwnd, None)
            if index > 0:
                callbacks[index - 1](self)

    return TrayIcon(*args)
