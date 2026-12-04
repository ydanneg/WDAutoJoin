"""WarDogs faction picker for Windows."""
import json
import logging
import os
from pathlib import Path
from queue import Empty, SimpleQueue
from math import ceil

from card_detection import CardWatch, detect_cards

TEAMS = ("Синяя", "Красная", "Зелёная")
BRIGHT = ((74, 173, 226), (242, 74, 55), (27, 210, 76))
STOP_KEYS = ("Ctrl+Alt+F10", "Ctrl+Alt+F11", "Ctrl+Alt+F12",
             "Ctrl+Shift+F11", "Ctrl+Shift+F12")
SELECTION_KEYS = ("Ctrl+Alt", "Ctrl+Shift", "Alt+Shift")


def pynput_binding(chord):
    return "+".join(f"<{key.lower()}>" for key in chord.split("+"))


def main():
    import ctypes

    # Set awareness before creating Tk windows or initializing the mouse hooks.
    user32 = ctypes.windll.user32
    if not user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4)):
        user32.SetProcessDPIAware()

    import tkinter as tk
    from tkinter import messagebox, ttk
    from PIL import Image, ImageDraw, ImageGrab
    from pynput import keyboard, mouse
    import pystray
    import win32api
    import win32con
    import win32gui

    folder = Path(os.environ["APPDATA"]) / "WardogsClicker"
    folder.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(filename=folder / "clicker.log", encoding="utf-8", level=logging.ERROR)
    config_path = folder / "settings.json"
    commands = SimpleQueue()
    watch = None
    overlay_position = None
    team = 0
    stop_shortcut, selection_modifier = STOP_KEYS[0], SELECTION_KEYS[0]
    settings_window = None

    try:
        if config_path.exists():
            saved = json.loads(config_path.read_text(encoding="utf-8"))
            saved_stop = saved.get("stop_shortcut", saved.get("activation"))
            saved_selection = saved.get("selection_modifier", saved.get("learning"))
            if saved_stop in STOP_KEYS:
                stop_shortcut = saved_stop
            if saved_selection in SELECTION_KEYS:
                selection_modifier = saved_selection
    except (OSError, ValueError, TypeError, AttributeError):
        logging.exception("Could not load shortcut settings")

    def save():
        temporary = config_path.with_suffix(".tmp")
        data = {
            "stop_shortcut": stop_shortcut,
            "selection_modifier": selection_modifier,
        }
        temporary.write_text(json.dumps(data), encoding="utf-8")
        temporary.replace(config_path)

    root = tk.Tk()
    root.withdraw()
    root.overrideredirect(True)
    root.geometry("270x30")
    root.attributes("-topmost", True)
    root.attributes("-transparentcolor", "#ff00ff")
    canvas = tk.Canvas(root, width=270, height=30, bg="#ff00ff", highlightthickness=0)
    canvas.pack()
    canvas.create_rectangle(0, 0, 269, 29, fill="#202020", outline="#aaaaaa")
    dot = canvas.create_oval(8, 8, 22, 22, outline="#111111", fill="#ffffff")
    status_text = canvas.create_text(30, 15, anchor="w", fill="white", font=("Segoe UI", 10))
    root.update_idletasks()
    overlay = win32gui.GetParent(root.winfo_id())
    style = win32gui.GetWindowLong(overlay, win32con.GWL_EXSTYLE)
    win32gui.SetWindowLong(
        overlay, win32con.GWL_EXSTYLE,
        style | win32con.WS_EX_NOACTIVATE | win32con.WS_EX_TRANSPARENT | win32con.WS_EX_TOOLWINDOW,
    )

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

    tray = pystray.Icon(
        "WardogsClicker", icon_image((135, 135, 135)), "WarDogs · выключен",
        pystray.Menu(
            pystray.MenuItem("Настройка клавиш…", lambda: commands.put(("settings",))),
            pystray.MenuItem("Остановить", lambda: commands.put(("stop",))),
            pystray.MenuItem("Выход", lambda: commands.put(("quit",))),
        ),
    )
    tray.run_detached()

    def notify(message):
        tray.notify(message, "WarDogs Clicker")

    def stop(reason=None):
        nonlocal watch, overlay_position
        if watch is not None:
            win32gui.ShowWindow(overlay, win32con.SW_HIDE)
            tray.icon = icon_image((135, 135, 135))
            tray.title = "WarDogs · выключен"
        watch = None
        overlay_position = None
        if reason:
            tray.title = f"WarDogs · {reason}"
            notify(reason)

    def client(hwnd):
        left, top = win32gui.ClientToScreen(hwnd, (0, 0))
        _, _, width, height = win32gui.GetClientRect(hwnd)
        return left, top, width, height

    def capture_card(x, y):
        hwnd = win32gui.GetForegroundWindow()
        bounds = client(hwnd)
        left, top, width, height = bounds
        if not (left <= x < left + width and top <= y < top + height):
            raise ValueError("Нажмите внутри карточки в активном окне игры.")
        image = ImageGrab.grab(bbox=(left, top, left + width, top + height), all_screens=True)
        return hwnd, bounds, (x - left, y - top), image

    def show_watch():
        nonlocal overlay_position
        canvas.itemconfigure(dot, fill="#%02x%02x%02x" % BRIGHT[team])
        if watch.missing_since is not None:
            status = f"{TEAMS[team]} · нет карточек · {ceil(watch.remaining)} с"
        else:
            status = f"{TEAMS[team]} · ожидание · {stop_shortcut}"
        canvas.itemconfigure(status_text, text=status)
        # Avoid recreating the native tray icon on every screen sample.
        if overlay_position is None:
            tray.icon = icon_image(BRIGHT[team])
        tray.title = f"WarDogs · {status}"
        left, top, width, _ = client(watch.hwnd)
        px, py = watch.capture_box[:2]
        indicator = (left + max(0, min(px, width - 270)), top + max(0, py - 36))
        if overlay_position != indicator:
            win32gui.SetWindowPos(
                overlay, win32con.HWND_TOPMOST, *indicator, 270, 30,
                win32con.SWP_NOACTIVATE | win32con.SWP_SHOWWINDOW,
            )
            overlay_position = indicator

    def select_card(recorded):
        nonlocal watch, team
        stop()
        hwnd, bounds, position, image = recorded
        if win32gui.GetForegroundWindow() != hwnd or client(hwnd) != bounds:
            raise ValueError("Окно изменилось. Нажмите на карточку ещё раз.")
        layout = detect_cards(image, position)
        if win32gui.GetForegroundWindow() != hwnd or client(hwnd) != bounds:
            raise ValueError("Окно изменилось. Нажмите на карточку ещё раз.")
        team = layout.team_at(*position)
        watch = CardWatch(hwnd, team, layout, image)
        show_watch()
        notify(f"{TEAMS[team]} · ожидание начато. {stop_shortcut} — остановить.")

    def game_active():
        return (win32gui.GetForegroundWindow() == watch.hwnd
                and not win32gui.IsIconic(watch.hwnd)
                and not any(win32api.GetAsyncKeyState(key) & 0x8000
                            for key in (win32con.VK_LWIN, win32con.VK_RWIN)))

    def pause_watch():
        nonlocal overlay_position
        if not watch.paused:
            watch.pause()
            win32gui.ShowWindow(overlay, win32con.SW_HIDE)
            overlay_position = None
            tray.title = f"WarDogs · {TEAMS[team]} · пауза: вернитесь в игру"

    def tick():
        hwnd = watch.hwnd
        if not win32gui.IsWindow(hwnd):
            stop("Остановлено: окно игры закрыто.")
            return
        if not game_active():
            pause_watch()
            return
        bounds = client(hwnd)
        left, top, width, height = bounds
        if (width, height) != watch.window_size:
            stop("Остановлено: размер окна изменился.")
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
            stop("Остановлено: карточки не видны уже 10 секунд.")
            return
        if action == "click":
            # Let the selection gesture finish before sending an ordinary click.
            if any(win32api.GetAsyncKeyState(key) & 0x8000 for key in (
                win32con.VK_CONTROL, win32con.VK_MENU, win32con.VK_SHIFT, win32con.VK_LBUTTON,
            )):
                return
            if client(hwnd) != bounds:
                stop("Остановлено: окно переместилось во время чтения экрана.")
                return
            if not game_active():
                pause_watch()
                return
            previous = win32api.GetCursorPos()
            win32api.SetCursorPos((x, y))
            try:
                win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
                win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
            finally:
                win32api.SetCursorPos(previous)
            stop(f"{TEAMS[team]} · карточка доступна, клик выполнен.")
            return
        show_watch()

    def on_click(x, y, button, pressed):
        if not pressed or button != mouse.Button.left:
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
                commands.put(("notify", "Не удалось прочитать карточки. Откройте игру в оконном режиме без рамки."))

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
        window.title("WarDogs · Настройка клавиш")
        window.resizable(False, False)
        panel = ttk.Frame(window, padding=16)
        panel.pack(fill="both", expand=True)
        ttk.Label(panel, text="Остановка").grid(row=0, column=0, sticky="w", pady=5)
        stop_choice = ttk.Combobox(panel, values=STOP_KEYS, state="readonly", width=19)
        stop_choice.set(stop_shortcut)
        stop_choice.grid(row=0, column=1, padx=(12, 0), sticky="ew")
        ttk.Label(panel, text="Выбор карточки").grid(row=1, column=0, sticky="w", pady=5)
        selection_choice = ttk.Combobox(
            panel, values=tuple(f"{choice}+ЛКМ" for choice in SELECTION_KEYS),
            state="readonly", width=19,
        )
        selection_choice.set(f"{selection_modifier}+ЛКМ")
        selection_choice.grid(row=1, column=1, padx=(12, 0), sticky="ew")

        def apply():
            nonlocal stop_shortcut, selection_modifier, keys
            previous = stop_shortcut, selection_modifier
            stop_shortcut = stop_choice.get()
            selection_modifier = selection_choice.get().removesuffix("+ЛКМ")
            try:
                save()
            except OSError as error:
                stop_shortcut, selection_modifier = previous
                messagebox.showerror("WarDogs Clicker", str(error), parent=window)
                return
            if stop_shortcut != previous[0]:
                keys.stop()
                keys = listen_for_keys(stop_shortcut)
            window.destroy()

        ttk.Button(panel, text="Сохранить", command=apply).grid(
            row=2, column=1, sticky="e", pady=(12, 0),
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
                notify(str(error))
        root.after(20, process_commands)

    def check_color():
        if watch is not None:
            try:
                tick()
            except Exception:
                logging.exception("Color check failed")
                stop("Ошибка чтения экрана. См. clicker.log.")
        root.after(60, check_color)

    try:
        root.after(20, process_commands)
        root.after(60, check_color)
        root.mainloop()
    except Exception as error:
        logging.exception("Application failed")
        messagebox.showerror("WarDogs Clicker", str(error))
    finally:
        keys.stop()
        clicks.stop()
        tray.stop()
        root.destroy()


if __name__ == "__main__":
    main()
