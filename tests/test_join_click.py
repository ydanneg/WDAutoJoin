import ctypes
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from wd_autojoin.join_click import Input, JoinClick, mouse_button_sender


class JoinClickTests(unittest.TestCase):
    def setUp(self):
        self.now = 0.0
        self.move, self.button = Mock(), Mock()
        self.click = JoinClick(lambda: (20, 30), self.move, self.button, lambda: self.now)

    def test_press_is_immediate_then_release_and_cursor_restore_are_separate(self):
        events = []
        self.move.side_effect = lambda point: events.append(('move', point))
        self.button.side_effect = lambda down: events.append(('button', down))
        self.click.start((500, 600))
        self.move.assert_called_once_with((500, 600))
        self.assertEqual(events, [('move', (500, 600)), ('button', True)])
        self.now = .029
        self.assertFalse(self.click.advance())
        self.button.assert_called_once_with(True)
        self.now = .03
        self.assertTrue(self.click.advance())
        self.assertEqual([call.args[0] for call in self.button.call_args_list], [True, False])
        self.move.assert_called_once_with((500, 600))
        self.now = .059
        self.assertFalse(self.click.advance())
        self.move.assert_called_once_with((500, 600))
        self.now = .06
        self.assertFalse(self.click.advance())
        self.move.assert_called_with((20, 30))
        self.assertFalse(self.click.active)
        self.assertFalse(self.click.advance())

    def test_configured_settle_delay_can_still_be_cancelled_before_press(self):
        with patch('wd_autojoin.join_click.MOVE_SETTLE_MS', 30):
            self.click.start((500, 600))
        self.click.cancel()
        self.now = 10
        self.assertFalse(self.click.advance())
        self.button.assert_not_called()
        self.move.assert_called_with((20, 30))

    def test_cancelling_held_click_releases_and_restores_cursor_once(self):
        self.click.start((500, 600))
        self.click.cancel()
        self.click.cancel()
        self.assertEqual([call.args[0] for call in self.button.call_args_list], [True, False])
        self.assertEqual([call.args[0] for call in self.move.call_args_list], [(500, 600), (20, 30)])
        self.assertFalse(self.click.active)

    def test_rejected_input_raises_instead_of_reporting_completed_attempt(self):
        user32 = SimpleNamespace(SendInput=Mock(return_value=0))
        sender = mouse_button_sender(user32)
        with self.assertRaisesRegex(RuntimeError, 'Windows'):
            sender(True)

    def test_sendinput_uses_native_mouse_layout_and_button_flags(self):
        recorded = []

        def send_input(count, pointer, size):
            event = ctypes.cast(pointer, ctypes.POINTER(Input)).contents
            recorded.append((count, event.type, event.mi.dwFlags, size))
            return 1

        user32 = SimpleNamespace(SendInput=Mock(side_effect=send_input))
        sender = mouse_button_sender(user32)
        sender(True)
        sender(False)
        size = 40 if ctypes.sizeof(ctypes.c_void_p) == 8 else 28
        self.assertEqual(recorded, [(1, 0, 0x0002, size), (1, 0, 0x0004, size)])


if __name__ == '__main__':
    unittest.main()
