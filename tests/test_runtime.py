"""Exercise the real app loop with simulated screens and Windows input."""
import ctypes
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from wd_autojoin.app import BRIGHT, main
from wd_autojoin.join_click import Input

from tests.helpers import CARD_CENTERS, dialog, filter_capture, load_capture


class RuntimeTests(unittest.TestCase):
    def test_green_becomes_available_clicks_retries_and_restores_banner(self):
        for language in ('en', 'ru'):
            with self.subTest(language=language):
                self.exercise_wait_and_click(dialog()[0], dialog(levels=BRIGHT)[0],
                                             (1185, 600), language=language)

    def test_real_screenshot_transitions_send_clicks_only_to_the_selected_card(self):
        for team, inactive, available in (
            (0, 'b0r1g0', 'b1r0g0'),
            (1, 'b1r0g0', 'b0r1g0'),
            (2, 'b1r0g0', 'b1r0g1'),
        ):
            with self.subTest(team=team):
                self.exercise_wait_and_click(load_capture(inactive), load_capture(available),
                                             CARD_CENTERS[team])

    def test_filtered_card_activation_sends_clicks_instead_of_losing_the_cards(self):
        for team, inactive, available in (
            (0, 'b0r1g0', 'b1r0g0'),
            (1, 'b1r0g0', 'b0r1g0'),
            (2, 'b1r0g0', 'b1r0g1'),
        ):
            with self.subTest(team=team):
                self.exercise_wait_and_click(
                    filter_capture(load_capture(inactive), gain=2, offset=-25),
                    filter_capture(load_capture(available), gain=2, offset=-25),
                    CARD_CENTERS[team])

    def exercise_wait_and_click(self, inactive, available, selection, language="en"):
        waiting = {"en": "waiting", "ru": "ожидание"}[language]
        now = [100.0]
        screen = [inactive]
        foreground = [42]
        position = [(100, 100)]
        window_origin = [(150, 90)]
        callbacks, key_states, events = {}, {}, []
        scheduled_delays = {}
        constants = """GWL_EXSTYLE WS_EX_NOACTIVATE WS_EX_TOOLWINDOW WS_EX_TRANSPARENT
            WM_MOUSEACTIVATE MA_NOACTIVATE GWL_WNDPROC SW_HIDE MONITOR_DEFAULTTONEAREST
            HWND_TOPMOST SWP_NOACTIVATE SWP_SHOWWINDOW VK_LWIN VK_RWIN VK_CONTROL
            VK_MENU VK_SHIFT VK_LBUTTON""".split()
        con = SimpleNamespace(**{name: 1 << i for i, name in enumerate(constants)})
        api, gui, user32, tk, tray, mouse, keyboard = (Mock() for _ in range(7))
        startup_enabled = Mock(return_value=False)
        set_startup_enabled = Mock()
        root, canvas = Mock(), Mock()
        tk.Tk.return_value, tk.Canvas.return_value = root, canvas
        stop_choice, selection_choice = Mock(), Mock()
        tk.ttk.Combobox.side_effect = [stop_choice, selection_choice]
        stop_choice.get.return_value = 'Ctrl+Alt+F11'
        selection_choice.current.return_value = 1
        gui.GetParent.return_value = 123
        gui.GetWindowLong.return_value = 0
        gui.GetForegroundWindow.side_effect = lambda: foreground[0]
        gui.IsWindow.return_value = True
        gui.IsIconic.return_value = False
        gui.ClientToScreen.side_effect = lambda hwnd, point: window_origin[0]
        gui.GetClientRect.return_value = (0, 0, *screen[0].size)
        gui.GetWindowRect.return_value = (0, 0, 320, 30)
        api.GetAsyncKeyState.side_effect = lambda key: key_states.get(key, 0)
        api.GetCursorPos.side_effect = lambda: position[0]
        api.SetCursorPos.side_effect = lambda point: position.__setitem__(0, point)
        api.GetMonitorInfo.return_value = {"Work": (0, 0, 4096, 2160)}

        def schedule(delay, callback):
            callbacks[callback.__name__] = callback
            scheduled_delays[callback.__name__] = delay

        root.after.side_effect = schedule

        def send_input(count, pointer, size):
            flags = ctypes.cast(pointer, ctypes.POINTER(Input)).contents.mi.dwFlags
            events.append((now[0], flags, position[0]))
            key_states[con.VK_LBUTTON] = 0x8000 if flags == 2 else 0
            return 1

        user32.SendInput.side_effect = send_input

        def step():
            now[0] += scheduled_delays['check_color'] / 1000 + .001
            callbacks['check_color']()

        def advance_until(predicate):
            for _ in range(100):
                if predicate():
                    return
                step()
            self.fail('Timed out waiting for the click sequence')

        def banner_text():
            return next(call.kwargs['text'] for call in reversed(canvas.itemconfigure.call_args_list)
                        if 'text' in call.kwargs)

        def select(point):
            key_states.update({con.VK_CONTROL: 0x8000, con.VK_MENU: 0x8000})
            left, top = window_origin[0]
            mouse.Listener.call_args.kwargs['on_click'](left + point[0], top + point[1],
                                                       mouse.Button.left, True)
            callbacks['process_commands']()
            key_states.clear()

        def scenario():
            expected_menu = {'en': ['Settings…', 'Stop', 'Exit'],
                             'ru': ['Настройки…', 'Остановить', 'Выход']}[language]
            self.assertEqual([call.args[0] for call in tray.MenuItem.call_args_list], expected_menu)
            self.assertLessEqual(scheduled_delays['check_color'], 10)
            self.assertLessEqual(scheduled_delays['process_commands'], 10)
            # Start on an unavailable card with the ordinary selection gesture.
            select(selection)
            self.assertIn(f'{waiting} (0)', banner_text())
            step()
            self.assertEqual(events, [])
            screen[0] = available
            available_at = now[0]
            hide_call_count = len(gui.ShowWindow.call_args_list)
            show_call_count = len(gui.SetWindowPos.call_args_list)
            step()
            # First available capture must move and press in this same callback.
            self.assertEqual([event[1] for event in events], [2])
            self.assertEqual(events[0][0], now[0])
            advance_until(lambda: len(events) == 2 and position[0] == (100, 100))
            self.assertEqual([event[1] for event in events], [2, 4])
            self.assertLessEqual(events[0][0] - available_at, .012)
            self.assertGreaterEqual(events[1][0] - events[0][0], .03)
            self.assertLess(events[1][0] - events[0][0], .05)
            self.assertEqual(events[0][2], events[1][2])
            target = (window_origin[0][0] + selection[0], window_origin[0][1] + selection[1])
            self.assertEqual(events[0][2], target)
            self.assertEqual(position[0], (100, 100))
            self.assertIn(f'{waiting} (1)', banner_text())
            self.assertGreater(len(gui.SetWindowPos.call_args_list), show_call_count)
            self.assertEqual(len(gui.ShowWindow.call_args_list), hide_call_count + 1)
            # A rejected join leaves the dialog up: keep watching and try again.
            advance_until(lambda: '(2)' in banner_text())
            self.assertIn(f'{waiting} (2)', banner_text())
            self.assertEqual([event[1] for event in events], [2, 4, 2, 4])
            self.assertEqual([event[2] for event in events], [target] * 4)
            self.assertGreaterEqual(events[2][0] - events[1][0], .125)
            self.assertLess(events[2][0] - events[0][0], .325)
            # Switching apps must prevent further presses.
            window_origin[0] = (-640, 80)
            foreground[0] = 43
            for _ in range(30):
                step()
            self.assertEqual(len(events), 4)
            self.assertIn(f'{waiting} (2)', banner_text())
            # Returning uses a fresh capture; cancel a held click on focus loss.
            foreground[0] = 42
            advance_until(lambda: events[-1][1] == 2)
            self.assertEqual(events[-1][1], 2)
            self.assertEqual(events[-1][2], (-640 + selection[0], 80 + selection[1]))
            foreground[0] = 43
            step()
            self.assertEqual(events[-1][1], 4)
            self.assertEqual(position[0], (100, 100))
            # Both direct reselection and Stop followed by Start reset the count.
            foreground[0] = 42
            for stopped in (False, True):
                if stopped:
                    next(iter(keyboard.GlobalHotKeys.call_args.args[0].values()))()
                    callbacks['process_commands']()
                screen[0] = inactive
                new_point = (selection[0] + (5 if stopped else -5), selection[1] + 7)
                select(new_point)
                self.assertIn(f'{waiting} (0)', banner_text())
                previous_events = len(events)
                screen[0] = available
                advance_until(lambda: f'{waiting} (1)' in banner_text())
                self.assertEqual(len(events), previous_events + 2)
                advance_until(lambda: f'{waiting} (2)' in banner_text())
                self.assertEqual(len(events), previous_events + 4)
                target = (-640 + new_point[0], 80 + new_point[1])
                self.assertEqual([event[2] for event in events[previous_events:]], [target] * 4)
            # An already available selection still waits for the user's held
            # selection modifiers to be released, then presses on the next capture.
            previous_events = len(events)
            select(selection)
            self.assertEqual(len(events), previous_events)
            step()
            self.assertEqual(len(events), previous_events + 1)
            self.assertEqual(events[-1][1], 2)
            self.assertEqual(events[-1][0], now[0])
            # Displayed shortcut text is localized; persisted modifier values are stable.
            tray.MenuItem.call_args_list[0].args[1]()
            callbacks['process_commands']()
            title = {'en': 'Settings', 'ru': 'Настройки'}[language]
            tk.Toplevel.return_value.title.assert_called_once_with(f'WDAutoJoin · {title}')
            startup_choice = tk.BooleanVar.return_value
            startup_choice.set.assert_called_with(False)
            startup_enabled.return_value = True
            callbacks['check_startup']()
            startup_choice.set.assert_called_with(True)
            startup_enabled.return_value = False
            startup_choice.get.return_value = False
            tk.ttk.Checkbutton.call_args.kwargs['command']()
            set_startup_enabled.assert_called_once_with(False)
            startup_choice.set.assert_called_with(False)
            suffix = {'en': 'LMB', 'ru': 'ЛКМ'}[language]
            self.assertEqual(tk.ttk.Combobox.call_args_list[1].kwargs['values'][0],
                             f'Ctrl+Alt+{suffix}')
            selection_choice.current.assert_called_once_with(0)
            save_label = {'en': 'Save', 'ru': 'Сохранить'}[language]
            self.assertEqual(tk.ttk.Button.call_args.kwargs['text'], save_label)
            tk.ttk.Button.call_args.kwargs['command']()
            saved = json.loads((Path(temporary) / 'settings.json').read_text(encoding='utf-8'))
            self.assertEqual(saved['selection_modifier'], 'Ctrl+Shift')
            self.assertEqual(saved['stop_shortcut'], 'Ctrl+Alt+F11')

        def capture(bbox, **kwargs):
            left, top = window_origin[0]
            l, t, r, b = bbox
            return screen[0].crop((l - left, t - top, r - left, b - top))

        root.mainloop.side_effect = scenario
        modules = {'tkinter': tk, 'pynput': SimpleNamespace(keyboard=keyboard, mouse=mouse),
                   'pystray': tray, 'win32api': api, 'win32gui': gui, 'win32con': con,
                   'win32event': Mock(), 'winerror': SimpleNamespace(ERROR_ALREADY_EXISTS=183)}
        with tempfile.TemporaryDirectory() as temporary, \
                patch('wd_autojoin.localization.LANGUAGE', language), \
                patch.dict('os.environ', {'APPDATA': temporary}), \
                patch.dict('sys.modules', modules), \
                patch.object(ctypes, 'windll', SimpleNamespace(user32=user32), create=True), \
                patch('wd_autojoin.app.settings_path', return_value=Path(temporary) / 'settings.json'), \
                patch('wd_autojoin.app.startup_enabled', startup_enabled), \
                patch('wd_autojoin.app.set_startup_enabled', set_startup_enabled), \
                patch('wd_autojoin.app.create_tray_icon', tray.Icon), \
                patch('wd_autojoin.app.logging.basicConfig'), \
                patch('wd_autojoin.app.logging.exception') as errors, \
                patch('PIL.ImageGrab.grab', side_effect=capture), \
                patch('wd_autojoin.join_click.monotonic', side_effect=lambda: now[0]), \
                patch('wd_autojoin.card_detection.monotonic', side_effect=lambda: now[0]):
            main()
        tk.messagebox.showerror.assert_not_called()
        errors.assert_not_called()


if __name__ == '__main__':
    unittest.main()
