"""WarDogs faction picker for Windows."""
from dataclasses import asdict, dataclass
import json
import logging
import os
from pathlib import Path
from queue import Empty, SimpleQueue
from statistics import median
from math import ceil

from card_detection import CardWatch, detect_cards

TEAMS = ("Синяя", "Красная", "Зелёная")
BRIGHT = ((74, 173, 226), (242, 74, 55), (27, 210, 76))
DIM = ((21, 52, 74), (71, 23, 17), (11, 53, 27))
ACTIVATION_KEYS = ("Ctrl+Alt+F10", "Ctrl+Alt+F11", "Ctrl+Alt+F12",
                   "Ctrl+Shift+F11", "Ctrl+Shift+F12")
LEARNING_KEYS = ("Ctrl+Alt", "Ctrl+Shift", "Alt+Shift")


def pynput_binding(chord):
    return "+".join(f"<{key.lower()}>" for key in chord.split("+"))



def distance(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def brightness(rgb):
    return sum(channel * weight for channel, weight in zip(rgb, (299, 587, 114)))


def guess_team(color):
    team = min(range(len(TEAMS)), key=lambda index: distance(color, BRIGHT[index]))
    return team if distance(color, BRIGHT[team]) < 80 ** 2 else None


@dataclass
class Calibration:
    exe: str
    x: int
    y: int
    width: int
    height: int
    dim: tuple
    bright: tuple | None


class Watch:
    def __init__(self, point, hwnd):
        self.point = point
        self.hwnd = hwnd
        self.after_click = False
        self.matches = 0
        bright, dim = brightness(point.bright), brightness(point.dim)
        self.threshold = (bright + dim) / 2
        self.direction = 1 if bright > dim else -1
        self.tolerance = min(45 ** 2, distance(point.bright, point.dim) / 4)
        self.dim_tolerance = min(
            self.tolerance, max(12 ** 2, distance(point.dim, (0, 0, 0)) / 4)
        )

    def observe(self, color):
        position = self.direction * (brightness(color) - self.threshold)
        bright = position > 0 and distance(color, self.point.bright) <= self.tolerance
        dim = position < 0 and distance(color, self.point.dim) <= self.dim_tolerance
        if not (bright or dim):
            return "stop"
        if self.after_click:
            self.matches = self.matches + 1 if dim else 0
            if self.matches >= 2:
                self.after_click = False
                self.matches = 0
        else:
            self.matches = self.matches + 1 if bright else 0
            if self.matches >= 3:
                self.after_click = True
                self.matches = 0
                return "click"
        return "wait"


def main():
    import ctypes
    from ctypes import wintypes
    from configparser import ConfigParser
    import sys

    # Set awareness before creating Tk windows or initializing the mouse hooks.
    user32 = ctypes.windll.user32
    if not user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4)):
        user32.SetProcessDPIAware()

    import tkinter as tk
    from tkinter import messagebox, ttk
    import psutil
    from PIL import Image, ImageDraw, ImageGrab
    from pynput import keyboard, mouse
    import pystray
    import win32api
    import win32con
    import win32gui
    import win32process

    get_pixel = ctypes.windll.gdi32.GetPixel
    get_pixel.argtypes = (wintypes.HDC, ctypes.c_int, ctypes.c_int)
    get_pixel.restype = wintypes.DWORD
    folder = Path(os.environ["APPDATA"]) / "WardogsClicker"
    folder.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(filename=folder / "clicker.log", encoding="utf-8", level=logging.ERROR)
    config_path = folder / "settings.json"
    commands = SimpleQueue()
    watch = None
    overlay_position = None
    points = {}
    team = 0
    activation, learning = ACTIVATION_KEYS[0], LEARNING_KEYS[0]
    settings_window = None
    card_mode = False

    try:
        if config_path.exists():
            saved = json.loads(config_path.read_text(encoding="utf-8"))
            team = int(saved["team"])
            if saved.get("activation") in ACTIVATION_KEYS:
                activation = saved["activation"]
            if saved.get("learning") in LEARNING_KEYS:
                learning = saved["learning"]
            points = {int(key): Calibration(**value) for key, value in saved["points"].items()}
        else:
            base = Path(sys.executable if getattr(sys, "frozen", False) else __file__).parent
            old = base / "WardogsClicker.ini"
            if old.exists():
                raw = old.read_bytes()
                ini = ConfigParser(interpolation=None)
                encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "mbcs"
                ini.read_string(raw.decode(encoding))

                def rgb(number):
                    value = int(number, 16 if number.lower().startswith("0x") else 10)
                    return tuple((value >> shift) & 255 for shift in (16, 8, 0))

                team = ini.getint("General", "LastTeam", fallback=1) - 1
                for index in range(len(TEAMS)):
                    section = f"Team{index + 1}"
                    data = ini.get(section, "Point", fallback="")
                    if data:
                        exe, w, h, x, y, dim = data.split("|")
                        bright = ini.get(section, "Ready", fallback="")
                        points[index] = Calibration(
                            exe, int(x), int(y), int(w), int(h), rgb(dim),
                            rgb(bright) if bright else None,
                        )
        if team not in range(len(TEAMS)):
            team = 0
    except (OSError, ValueError, TypeError, KeyError):
        logging.exception("Could not load calibration")
        team, points = 0, {}

    def save():
        temporary = config_path.with_suffix(".tmp")
        data = {
            "team": team,
            "activation": activation,
            "learning": learning,
            "points": {key: asdict(value) for key, value in points.items()},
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

    def executable(hwnd):
        _, pid = win32process.GetWindowThreadProcessId(hwnd)
        return psutil.Process(pid).name()

    def sample(x, y, bounds):
        left, top, width, height = bounds
        dc = win32gui.GetDC(0)
        colors = []
        try:
            for py in range(max(y - 2, top), min(y + 3, top + height)):
                for px in range(max(x - 2, left), min(x + 3, left + width)):
                    value = get_pixel(dc, px, py)
                    if value == 0xFFFFFFFF:
                        raise OSError("Не удалось прочитать пиксели игры.")
                    colors.append((value & 255, (value >> 8) & 255, (value >> 16) & 255))
        finally:
            win32gui.ReleaseDC(0, dc)
        if not colors:
            raise OSError("Точка находится вне окна игры.")
        return tuple(int(median(channel)) for channel in zip(*colors))

    def capture(position=None):
        hwnd = win32gui.GetForegroundWindow()
        x, y = position if position is not None else win32api.GetCursorPos()
        bounds = client(hwnd)
        left, top, width, height = bounds
        if not (left <= x < left + width and top <= y < top + height):
            raise OSError("Наведите курсор на эмблему в активном окне.")
        return hwnd, bounds, x, y, sample(x, y, bounds)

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
        if isinstance(watch, CardWatch) and watch.missing_since is not None:
            status = f"{TEAMS[team]} · нет карточек · {ceil(watch.remaining)} с"
        else:
            status = f"{TEAMS[team]} · ожидание · {activation}"
        canvas.itemconfigure(status_text, text=status)
        # Avoid recreating the native tray icon on every screen sample.
        if overlay_position is None:
            tray.icon = icon_image(BRIGHT[team])
        tray.title = f"WarDogs · {status}"
        left, top, width, _ = client(watch.hwnd)
        if isinstance(watch, CardWatch):
            px, py = watch.capture_box[:2]
            indicator = (left + max(0, min(px, width - 270)), top + max(0, py - 36))
        else:
            indicator = (left + max(0, width - 283), top + 13)
        if overlay_position != indicator:
            win32gui.SetWindowPos(
                overlay, win32con.HWND_TOPMOST, *indicator, 270, 30,
                win32con.SWP_NOACTIVATE | win32con.SWP_SHOWWINDOW,
            )
            overlay_position = indicator

    def select_card(recorded):
        nonlocal watch, team, card_mode
        stop()
        hwnd, bounds, position, image = recorded
        if win32gui.GetForegroundWindow() != hwnd or client(hwnd) != bounds:
            raise ValueError("Окно изменилось. Нажмите на карточку ещё раз.")
        layout = detect_cards(image, position)
        if win32gui.GetForegroundWindow() != hwnd or client(hwnd) != bounds:
            raise ValueError("Окно изменилось. Нажмите на карточку ещё раз.")
        team = layout.team_at(*position)
        l, t, r, b = layout.emblems[team]
        point = Calibration(executable(hwnd), (l + r) // 2, (t + b) // 2,
                            bounds[2], bounds[3], DIM[team], BRIGHT[team])
        watch = CardWatch(point, hwnd, team, layout, image)
        card_mode = True
        show_watch()
        notify(f"{TEAMS[team]} · ожидание начато. {activation} — остановить.")

    def toggle(hwnd):
        nonlocal watch
        if watch is not None:
            stop()
            return
        if card_mode:
            notify(f"Нажмите {learning}+ЛКМ на карточке, чтобы снова начать ожидание.")
            return
        point = points.get(team)
        if point is None or point.bright is None:
            notify(f"Нажмите {learning}+ЛКМ в любом месте нужной карточки.")
            return
        if executable(hwnd).casefold() != point.exe.casefold() or client(hwnd)[2:] != (
            point.width, point.height
        ):
            notify("Откройте откалиброванное окно игры с прежним размером.")
            return
        watch = Watch(point, hwnd)
        show_watch()

    def tick():
        nonlocal overlay_position
        hwnd = watch.hwnd
        if win32gui.GetForegroundWindow() != hwnd:
            stop("Остановлено: игра потеряла фокус.")
            return
        bounds = client(hwnd)
        left, top, width, height = bounds
        point = watch.point
        if (width, height) != (point.width, point.height):
            stop("Остановлено: размер окна изменился.")
            return
        x, y = left + point.x, top + point.y
        if isinstance(watch, CardWatch):
            l, t, r, b = watch.capture_box
            image = ImageGrab.grab(bbox=(left + l, top + t, left + r, top + b), all_screens=True)
            action = watch.observe(image)
        else:
            action = watch.observe(sample(x, y, bounds))
        if action == "stop":
            stop("Остановлено: карточки не видны уже 10 секунд." if isinstance(watch, CardWatch)
                 else "Остановлено: цвет эмблемы изменился.")
            return
        if action == "click" and win32gui.GetForegroundWindow() == hwnd:
            # Let the selection gesture finish before sending an ordinary click.
            if any(win32api.GetAsyncKeyState(key) & 0x8000 for key in (
                win32con.VK_CONTROL, win32con.VK_MENU, win32con.VK_SHIFT, win32con.VK_LBUTTON,
            )):
                return
            if client(hwnd) != bounds:
                stop("Остановлено: окно переместилось во время чтения экрана.")
                return
            previous = win32api.GetCursorPos()
            win32api.SetCursorPos((x, y))
            try:
                win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
                win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
            finally:
                win32api.SetCursorPos(previous)
            if isinstance(watch, CardWatch):
                stop(f"{TEAMS[team]} · карточка доступна, клик выполнен.")
                return
        show_watch()

    def learn(kind, recorded=None):
        nonlocal team, card_mode
        stop()
        card_mode = False
        if kind == "available":
            point = points.get(team)
            hwnd = win32gui.GetForegroundWindow()
            bounds = client(hwnd)
            if point is None or executable(hwnd).casefold() != point.exe.casefold() or (
                bounds[2:] != (point.width, point.height)
            ):
                raise ValueError("Сначала сохраните тёмный цвет через Ctrl+Alt+F7.")
            color = sample(bounds[0] + point.x, bounds[1] + point.y, bounds)
            if abs(brightness(color) - brightness(point.dim)) < 12000:
                raise ValueError("Разница яркости мала. Выберите более контрастную точку.")
            point.bright = color
        else:
            hwnd, (left, top, width, height), x, y, color = recorded or capture()
            selected = team
            if kind == "click":
                selected = guess_team(color)
                if selected is None:
                    raise ValueError("Кликните по сплошной яркой части эмблемы.")
            dim = color if kind == "dim" else DIM[selected]
            bright = color if kind == "click" else BRIGHT[selected] if kind == "preset" else None
            points[selected] = Calibration(executable(hwnd), x-left, y-top, width, height, dim, bright)
            team = selected
        save()
        notify(
            f"{TEAMS[team]} · {activation} запускает ожидание."
            if points[team].bright is not None else "Когда появится место, нажмите Ctrl+Alt+F8."
        )

    def on_click(x, y, button, pressed):
        if not pressed or button != mouse.Button.left:
            return
        modifiers = {
            name for name, key in (("Ctrl", win32con.VK_CONTROL), ("Alt", win32con.VK_MENU),
                                  ("Shift", win32con.VK_SHIFT))
            if win32api.GetAsyncKeyState(key) & 0x8000
        }
        if modifiers == set(learning.split("+")):
            try:
                # Read on button-down before the native click closes the menu.
                commands.put(("card", capture_card(x, y)))
            except Exception:
                logging.exception("Could not capture faction cards")
                commands.put(("notify", "Не удалось прочитать карточки. Откройте игру в оконном режиме без рамки."))

    def listen_for_keys(chord):
        listener = keyboard.GlobalHotKeys({
            pynput_binding(chord): lambda: commands.put(("toggle", win32gui.GetForegroundWindow())),
            "<ctrl>+<alt>+<f7>": lambda: commands.put(("learn", "dim")),
            "<ctrl>+<alt>+<f8>": lambda: commands.put(("learn", "available")),
            "<ctrl>+<alt>+<f9>": lambda: commands.put(("learn", "preset")),
            **{f"<ctrl>+<alt>+<f{i+1}>": lambda i=i: commands.put(("team", i))
               for i in range(len(TEAMS))},
        })
        listener.start()
        return listener

    keys = listen_for_keys(activation)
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
        ttk.Label(panel, text="Запуск и остановка").grid(row=0, column=0, sticky="w", pady=5)
        toggle_choice = ttk.Combobox(panel, values=ACTIVATION_KEYS, state="readonly", width=19)
        toggle_choice.set(activation)
        toggle_choice.grid(row=0, column=1, padx=(12, 0), sticky="ew")
        ttk.Label(panel, text="Выбор карточки").grid(row=1, column=0, sticky="w", pady=5)
        learn_choice = ttk.Combobox(
            panel, values=tuple(f"{choice}+ЛКМ" for choice in LEARNING_KEYS),
            state="readonly", width=19,
        )
        learn_choice.set(f"{learning}+ЛКМ")
        learn_choice.grid(row=1, column=1, padx=(12, 0), sticky="ew")

        def apply():
            nonlocal activation, learning, keys
            previous = activation, learning
            activation = toggle_choice.get()
            learning = learn_choice.get().removesuffix("+ЛКМ")
            try:
                save()
            except OSError as error:
                activation, learning = previous
                messagebox.showerror("WarDogs Clicker", str(error), parent=window)
                return
            if activation != previous[0]:
                keys.stop()
                keys = listen_for_keys(activation)
            window.destroy()

        ttk.Button(panel, text="Сохранить", command=apply).grid(
            row=2, column=1, sticky="e", pady=(12, 0),
        )

    def process_commands():
        nonlocal team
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
                elif name == "toggle":
                    toggle(*args)
                elif name == "card":
                    select_card(*args)
                elif name == "learn":
                    learn(*args)
                elif name == "team":
                    stop()
                    team = args[0]
                    save()
                    notify(TEAMS[team])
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
