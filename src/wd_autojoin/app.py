"""WDAutoJoin faction auto-joiner for WarDogs on Windows."""
import json
import logging
import os
from pathlib import Path
from queue import Empty, SimpleQueue
from math import ceil

from .build_config import (
    BANNER_SIZE,
    BRIGHT,
    COMMAND_INTERVAL_MS,
    DISAPPEAR_TIMEOUT_SECONDS,
    POLL_INTERVAL_MS,
    SELECTION_KEYS,
    STOP_KEYS,
)
from .card_detection import CardWatch, detect_cards
from .join_click import JoinClick, mouse_button_sender
from .localization import tr
from .startup import set_startup_enabled, startup_enabled
from .tray_menu import create_tray_icon


def banner_position(bounds, cards, offset=None):
    left, top, _, _ = bounds
    if offset is None:
        l, _, r, b = cards
        offset = ((l + r - BANNER_SIZE[0]) // 2, b + 8)
    return left + offset[0], top + offset[1]


def keep_banner_visible(position, work_area):
    x, y = position
    left, top, right, bottom = work_area
    width, height = BANNER_SIZE
    return (max(left, min(x, max(left, right - width))),
            max(top, min(y, max(top, bottom - height))))


def pynput_binding(chord):
    return "+".join(f"<{key.lower()}>" for key in chord.split("+"))


def settings_path(appdata):
    folder = Path(appdata) / "WDAutoJoin"
    folder.mkdir(parents=True, exist_ok=True)
    current = folder / "settings.json"
    legacy = Path(appdata) / "WardogsClicker" / "settings.json"
    if not current.exists() and legacy.is_file():
        current.write_bytes(legacy.read_bytes())
    return current


def main():
    import ctypes
    from ctypes import wintypes
    import win32api
    import win32event
    from winerror import ERROR_ALREADY_EXISTS

    # A manual launch after sign-in must not install a second set of hooks.
    instance = win32event.CreateMutex(None, False, r"Local\WDAutoJoin")
    if win32api.GetLastError() == ERROR_ALREADY_EXISTS:
        return

    # Set awareness before creating Tk windows or initializing the mouse hooks.
    user32 = ctypes.windll.user32
    if not user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4)):
        user32.SetProcessDPIAware()

    import tkinter as tk
    from tkinter import messagebox, ttk
    from PIL import Image, ImageDraw, ImageGrab
    from pynput import keyboard, mouse
    import pystray
    import win32con
    import win32gui

    config_path = settings_path(os.environ["APPDATA"])
    folder = config_path.parent
    logging.basicConfig(filename=folder / "wdautojoin.log", encoding="utf-8", level=logging.ERROR)
    commands = SimpleQueue()
    watch = None
    overlay_position = None
    overlay_offset = None
    drag_origin = None
    team = 0
    attempts = 0
    stop_shortcut, selection_modifier = STOP_KEYS[0], SELECTION_KEYS[0]
    settings_window = None
    teams = tuple(tr(key) for key in ("team_blue", "team_red", "team_green"))

    try:
        if config_path.exists():
            saved = json.loads(config_path.read_text(encoding="utf-8"))
            saved_stop = saved.get("stop_shortcut", saved.get("activation"))
            saved_selection = saved.get("selection_modifier", saved.get("learning"))
            if saved_stop in STOP_KEYS:
                stop_shortcut = saved_stop
            if saved_selection in SELECTION_KEYS:
                selection_modifier = saved_selection
            offset = saved.get("overlay_offset")
            if (isinstance(offset, list) and len(offset) == 2
                    and all(type(value) is int for value in offset)):
                overlay_offset = tuple(offset)
    except (OSError, ValueError, TypeError, AttributeError):
        logging.exception("Could not load shortcut settings")

    def save():
        temporary = config_path.with_suffix(".tmp")
        data = {
            "stop_shortcut": stop_shortcut,
            "selection_modifier": selection_modifier,
            "overlay_offset": overlay_offset,
        }
        temporary.write_text(json.dumps(data), encoding="utf-8")
        temporary.replace(config_path)

    root = tk.Tk()
    root.withdraw()
    root.overrideredirect(True)
    root.geometry("%dx%d" % BANNER_SIZE)
    root.attributes("-topmost", True)
    root.attributes("-transparentcolor", "#ff00ff")
    canvas = tk.Canvas(root, width=BANNER_SIZE[0], height=BANNER_SIZE[1],
                       bg="#ff00ff", highlightthickness=0, cursor="fleur")
    canvas.pack()
    canvas.create_rectangle(0, 0, BANNER_SIZE[0] - 1, BANNER_SIZE[1] - 1,
                            fill="#202020", outline="#aaaaaa")
    dot = canvas.create_oval(8, 8, 22, 22, outline="#111111", fill="#ffffff")
    status_text = canvas.create_text(30, 15, anchor="w", fill="white", font=("Segoe UI", 10))
    root.update_idletasks()
    overlay = win32gui.GetParent(root.winfo_id())
    style = win32gui.GetWindowLong(overlay, win32con.GWL_EXSTYLE)
    win32gui.SetWindowLong(
        overlay, win32con.GWL_EXSTYLE,
        (style | win32con.WS_EX_NOACTIVATE | win32con.WS_EX_TOOLWINDOW)
        & ~win32con.WS_EX_TRANSPARENT,
    )

    # Accept drag gestures without activating the banner or taking focus from the game.
    def overlay_wndproc(hwnd, message, wparam, lparam):
        if message == win32con.WM_MOUSEACTIVATE:
            return win32con.MA_NOACTIVATE
        return win32gui.CallWindowProc(previous_wndproc, hwnd, message, wparam, lparam)

    previous_wndproc = win32gui.SetWindowLong(overlay, win32con.GWL_WNDPROC, overlay_wndproc)
    # Keep a banner dragged over the cards out of screenshots used by detection.
    display_affinity = user32.SetWindowDisplayAffinity
    display_affinity.argtypes = (wintypes.HWND, wintypes.DWORD)
    display_affinity.restype = wintypes.BOOL
    if not display_affinity(overlay, 0x11):  # WDA_EXCLUDEFROMCAPTURE
        logging.warning("Could not exclude status banner from screen capture")

    # Let Tk map the canvas once. Subsequent visibility changes use Win32
    # so showing the indicator does not activate the Tk window.
    root.attributes("-alpha", 0.0)
    root.deiconify()
    root.update_idletasks()
    win32gui.ShowWindow(overlay, win32con.SW_HIDE)
    root.attributes("-alpha", 1.0)

    def icon_image(color):
        image = Image.new("RGBA", (32, 32))
        ImageDraw.Draw(image).ellipse((4, 4, 27, 27), fill=color)
        return image

    tray = create_tray_icon(
        "WDAutoJoin", icon_image((135, 135, 135)), f"WDAutoJoin · {tr('off')}",
        pystray.Menu(
            pystray.MenuItem(tr("settings_menu"), lambda: commands.put(("settings",))),
            pystray.MenuItem(tr("stop_menu"), lambda: commands.put(("stop",))),
            pystray.MenuItem(tr("quit_menu"), lambda: commands.put(("quit",))),
        ),
    )
    tray.run_detached()
    click = JoinClick(win32api.GetCursorPos, win32api.SetCursorPos, mouse_button_sender(user32))
    click_bounds = None

    def notify(message):
        tray.notify(message, "WDAutoJoin")

    def cancel_click():
        try:
            click.cancel()
        except Exception:
            logging.exception("Could not cancel join click")

    def stop(reason=None):
        nonlocal watch, overlay_position, drag_origin
        cancel_click()
        drag_origin = None
        if watch is not None:
            win32gui.ShowWindow(overlay, win32con.SW_HIDE)
            tray.icon = icon_image((135, 135, 135))
            tray.title = f"WDAutoJoin · {tr('off')}"
        watch = None
        overlay_position = None
        if reason:
            tray.title = f"WDAutoJoin · {reason}"
            notify(reason)

    def client(hwnd):
        left, top = win32gui.ClientToScreen(hwnd, (0, 0))
        _, _, width, height = win32gui.GetClientRect(hwnd)
        return left, top, width, height

    def place_banner(position):
        nonlocal overlay_position
        width, height = BANNER_SIZE
        monitor = win32api.MonitorFromRect((*position, position[0] + width, position[1] + height),
                                          win32con.MONITOR_DEFAULTTONEAREST)
        position = keep_banner_visible(position, win32api.GetMonitorInfo(monitor)["Work"])
        if overlay_position != position:
            win32gui.SetWindowPos(
                overlay, win32con.HWND_TOPMOST, *position, width, height,
                win32con.SWP_NOACTIVATE | win32con.SWP_SHOWWINDOW,
            )
            overlay_position = position

    def start_drag(event):
        nonlocal drag_origin
        if watch is None:
            return
        x, y, _, _ = win32gui.GetWindowRect(overlay)
        drag_origin = (event.x_root - x, event.y_root - y)
        watch.pause()

    def move_banner(event):
        if drag_origin is not None:
            place_banner((event.x_root - drag_origin[0], event.y_root - drag_origin[1]))

    def finish_drag(event):
        nonlocal drag_origin, overlay_offset
        if drag_origin is None:
            return
        try:
            move_banner(event)
            if watch is not None:
                left, top, _, _ = client(watch.hwnd)
                overlay_offset = (overlay_position[0] - left, overlay_position[1] - top)
                save()
        except Exception:
            logging.exception("Could not save banner position")
            notify(tr("save_position_error"))
        finally:
            drag_origin = None

    canvas.bind("<ButtonPress-1>", start_drag)
    canvas.bind("<B1-Motion>", move_banner)
    canvas.bind("<ButtonRelease-1>", finish_drag)

    def capture_card(x, y):
        hwnd = win32gui.GetForegroundWindow()
        bounds = client(hwnd)
        left, top, width, height = bounds
        if not (left <= x < left + width and top <= y < top + height):
            raise ValueError(tr("click_inside"))
        image = ImageGrab.grab(bbox=(left, top, left + width, top + height), all_screens=True)
        return hwnd, bounds, (x - left, y - top), image

    def show_watch():
        nonlocal overlay_position
        canvas.itemconfigure(dot, fill="#%02x%02x%02x" % BRIGHT[team])
        if watch.missing_since is not None:
            status = tr("banner_missing", team=teams[team], attempts=attempts,
                        seconds=ceil(watch.remaining))
        elif watch.ready:
            status = tr("banner_ready", team=teams[team], attempts=attempts)
        else:
            status = tr("banner_waiting", team=teams[team], attempts=attempts,
                        shortcut=stop_shortcut)
        canvas.itemconfigure(status_text, text=status)
        # Avoid recreating the native tray icon on every screen sample.
        if overlay_position is None:
            tray.icon = icon_image(BRIGHT[team])
        tray.title = f"WDAutoJoin · {status}"
        if drag_origin is None:
            indicator = banner_position(client(watch.hwnd), watch.capture_box, overlay_offset)
            if overlay_position != indicator:
                place_banner(indicator)

    def select_card(recorded):
        nonlocal watch, team, attempts
        stop()
        hwnd, bounds, position, image = recorded
        if win32gui.GetForegroundWindow() != hwnd or client(hwnd) != bounds:
            raise ValueError(tr("window_changed"))
        layout = detect_cards(image, position)
        if win32gui.GetForegroundWindow() != hwnd or client(hwnd) != bounds:
            raise ValueError(tr("window_changed"))
        team = layout.team_at(*position)
        watch = CardWatch(hwnd, team, layout, image, position)
        attempts = 0
        show_watch()
        if watch.ready:
            notify(tr("notify_available", team=teams[team]))
            tick()
        else:
            notify(tr("notify_waiting", team=teams[team], shortcut=stop_shortcut))

    def game_active():
        return (win32gui.GetForegroundWindow() == watch.hwnd
                and not win32gui.IsIconic(watch.hwnd)
                and not any(win32api.GetAsyncKeyState(key) & 0x8000
                            for key in (win32con.VK_LWIN, win32con.VK_RWIN)))

    def pause_watch():
        nonlocal overlay_position, drag_origin
        cancel_click()
        if not watch.paused:
            watch.pause()
        if overlay_position is not None:
            win32gui.ShowWindow(overlay, win32con.SW_HIDE)
            overlay_position = None
        drag_origin = None
        tray.title = f"WDAutoJoin · {tr('paused', team=teams[team])}"

    def tick():
        nonlocal overlay_position, click_bounds, attempts
        hwnd = watch.hwnd
        if not win32gui.IsWindow(hwnd):
            stop(tr("stopped_closed"))
            return
        if not game_active():
            pause_watch()
            return
        bounds = client(hwnd)
        left, top, width, height = bounds
        if (width, height) != watch.window_size:
            stop(tr("stopped_resized"))
            return
        if drag_origin is not None:
            return
        if click.active:
            if bounds != click_bounds:
                stop(tr("stopped_moved_click"))
                return
            if click.phase == "moving" and any(
                win32api.GetAsyncKeyState(key) & 0x8000 for key in (
                    win32con.VK_CONTROL, win32con.VK_MENU, win32con.VK_SHIFT, win32con.VK_LBUTTON,
                )
            ):
                cancel_click()
                watch.pause()
                show_watch()
                return
            if click.advance():
                attempts += 1
                watch.clicked()
            if not click.active:
                show_watch()
            return
        px, py = watch.click_position
        x, y = left + px, top + py
        l, t, r, b = watch.capture_box
        try:
            image = ImageGrab.grab(bbox=(left + l, top + t, left + r, top + b), all_screens=True)
        except OSError:
            if not game_active():
                pause_watch()
                return
            raise
        if not game_active():
            pause_watch()
            return
        action = watch.observe(image)
        if action == "stop":
            stop(tr("stopped_missing", seconds=DISAPPEAR_TIMEOUT_SECONDS))
            return
        if action == "click":
            # Let the selection gesture finish before sending an ordinary click.
            if any(win32api.GetAsyncKeyState(key) & 0x8000 for key in (
                win32con.VK_CONTROL, win32con.VK_MENU, win32con.VK_SHIFT, win32con.VK_LBUTTON,
            )):
                show_watch()
                return
            if client(hwnd) != bounds:
                stop(tr("stopped_moved_capture"))
                return
            if not game_active():
                pause_watch()
                return
            # The draggable banner may cover the target; hide it before clicking.
            win32gui.ShowWindow(overlay, win32con.SW_HIDE)
            overlay_position = None
            click_bounds = bounds
            click.start((x, y))
            return
        show_watch()

    def on_click(x, y, button, pressed):
        if not pressed or button != mouse.Button.left:
            return
        if win32gui.IsWindowVisible(overlay):
            l, t, r, b = win32gui.GetWindowRect(overlay)
            if l <= x < r and t <= y < b:
                return
        modifiers = {
            name for name, key in (("Ctrl", win32con.VK_CONTROL), ("Alt", win32con.VK_MENU),
                                  ("Shift", win32con.VK_SHIFT))
            if win32api.GetAsyncKeyState(key) & 0x8000
        }
        if modifiers == set(selection_modifier.split("+")):
            try:
                # Read on button-down before the native click closes the menu.
                commands.put(("card", capture_card(x, y)))
            except Exception:
                logging.exception("Could not capture faction cards")
                commands.put(("notify", tr("capture_error")))

    def listen_for_keys(chord):
        listener = keyboard.GlobalHotKeys({
            pynput_binding(chord): lambda: commands.put(("stop",)),
        })
        listener.start()
        return listener

    keys = listen_for_keys(stop_shortcut)
    clicks = mouse.Listener(on_click=on_click)
    clicks.start()

    def show_settings():
        nonlocal settings_window
        if settings_window is not None and settings_window.winfo_exists():
            settings_window.lift()
            return
        stop()
        window = settings_window = tk.Toplevel(root)
        window.title(f"WDAutoJoin · {tr('settings_title')}")
        window.resizable(False, False)
        panel = ttk.Frame(window, padding=16)
        panel.pack(fill="both", expand=True)
        ttk.Label(panel, text=tr("stop_label")).grid(row=0, column=0, sticky="w", pady=5)
        stop_choice = ttk.Combobox(panel, values=STOP_KEYS, state="readonly", width=19)
        stop_choice.set(stop_shortcut)
        stop_choice.grid(row=0, column=1, padx=(12, 0), sticky="ew")
        ttk.Label(panel, text=tr("selection_label")).grid(row=1, column=0, sticky="w", pady=5)
        selection_choice = ttk.Combobox(
            panel, values=tuple(tr("selection_shortcut", modifier=choice) for choice in SELECTION_KEYS),
            state="readonly", width=19,
        )
        selection_choice.current(SELECTION_KEYS.index(selection_modifier))
        selection_choice.grid(row=1, column=1, padx=(12, 0), sticky="ew")

        start_with_windows = tk.BooleanVar(window)

        def refresh_startup():
            try:
                start_with_windows.set(startup_enabled())
            except OSError:
                startup_checkbox.state(["disabled"])
            else:
                startup_checkbox.state(["!disabled"])

        def toggle_startup():
            try:
                set_startup_enabled(start_with_windows.get())
            except OSError as error:
                logging.exception("Could not change Windows startup setting")
                messagebox.showerror("WDAutoJoin", tr("startup_error", error=error), parent=window)
            refresh_startup()

        startup_checkbox = ttk.Checkbutton(
            panel, text=tr("startup_label"), variable=start_with_windows, command=toggle_startup,
        )
        startup_checkbox.grid(row=2, column=0, columnspan=2, sticky="w", pady=5)

        def check_startup():
            if window.winfo_exists():
                refresh_startup()
                root.after(1000, check_startup)

        check_startup()

        def apply():
            nonlocal stop_shortcut, selection_modifier, keys
            previous = stop_shortcut, selection_modifier
            stop_shortcut = stop_choice.get()
            selection_modifier = SELECTION_KEYS[selection_choice.current()]
            try:
                save()
            except OSError as error:
                stop_shortcut, selection_modifier = previous
                messagebox.showerror("WDAutoJoin", tr("save_settings_error", error=error), parent=window)
                return
            if stop_shortcut != previous[0]:
                keys.stop()
                keys = listen_for_keys(stop_shortcut)
            window.destroy()

        ttk.Button(panel, text=tr("save"), command=apply).grid(
            row=3, column=1, sticky="e", pady=(12, 0),
        )

    def process_commands():
        while True:
            try:
                name, *args = commands.get_nowait()
            except Empty:
                break
            try:
                if name == "quit":
                    root.quit()
                    return
                if name == "stop":
                    stop()
                elif name == "notify":
                    notify(*args)
                elif name == "settings":
                    show_settings()
                elif name == "card":
                    select_card(*args)
            except Exception as error:
                logging.exception("Command failed: %s", name)
                notify(tr("command_error", error=error))
        root.after(COMMAND_INTERVAL_MS, process_commands)

    def check_color():
        if watch is not None:
            try:
                tick()
            except Exception:
                logging.exception("Color check failed")
                stop(tr("screen_error"))
        root.after(POLL_INTERVAL_MS, check_color)

    try:
        root.after(COMMAND_INTERVAL_MS, process_commands)
        root.after(POLL_INTERVAL_MS, check_color)
        root.mainloop()
    except Exception as error:
        logging.exception("Application failed")
        messagebox.showerror("WDAutoJoin", tr("application_error", error=error))
    finally:
        cancel_click()
        keys.stop()
        clicks.stop()
        tray.stop()
        win32api.SetWindowLong(overlay, win32con.GWL_WNDPROC, previous_wndproc)
        root.destroy()
        instance.Close()


if __name__ == "__main__":
    main()
