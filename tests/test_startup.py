import struct
import unittest
from unittest.mock import MagicMock, patch

from wd_autojoin import startup
from wd_autojoin import __main__ as entrypoint


class StartupTests(unittest.TestCase):
    def setUp(self):
        self.registry = MagicMock()
        self.values = {}
        self.registry.OpenKey.side_effect = self.open_key
        self.registry.CreateKeyEx.side_effect = self.open_key
        self.registry.QueryValueEx.side_effect = self.query_value
        self.registry.SetValueEx.side_effect = self.set_value
        self.enterContext(patch.dict('sys.modules', winreg=self.registry))

    def open_key(self, root, path, *args):
        key = MagicMock()
        key.__enter__.return_value = path
        return key

    def query_value(self, key, name):
        if (key, name) not in self.values:
            raise FileNotFoundError(name)
        return self.values[key, name]

    def set_value(self, key, name, reserved, kind, value):
        self.values[key, name] = value, kind

    def test_portable_registration_stays_visible_when_disabled(self):
        self.assertFalse(startup.startup_enabled())
        startup.set_startup_enabled(False)
        self.assertFalse(self.values)

        command = '"C:\\Program Files\\WDAutoJoin.exe"'
        with patch.object(startup, 'startup_command', return_value=command):
            startup.set_startup_enabled(True)
        self.assertTrue(startup.startup_enabled())

        startup.set_startup_enabled(False)
        self.assertFalse(startup.startup_enabled())
        self.assertEqual(self.values[startup.RUN_KEY, startup.NAME], (command, self.registry.REG_SZ))

    def test_honors_windows_startup_approval_changes(self):
        self.values[startup.RUN_KEY, startup.NAME] = 'installed command', self.registry.REG_SZ
        self.assertTrue(startup.startup_enabled())
        for state in (2, 3, 6, 7):
            with self.subTest(state=state):
                self.values[startup.APPROVAL_KEY, startup.NAME] = (
                    struct.pack('<IQ', state, 0), self.registry.REG_BINARY,
                )
                self.assertEqual(startup.startup_enabled(), state in (2, 6))

        startup.set_startup_enabled(True)
        self.assertTrue(startup.startup_enabled())
        self.assertEqual(self.values[startup.RUN_KEY, startup.NAME][0], 'installed command')


class InstallerStartupTests(unittest.TestCase):
    def test_installer_can_set_startup_without_launching_app(self):
        with patch.object(entrypoint, 'run_app') as run_app, \
                patch.object(entrypoint, 'set_startup_enabled') as set_startup:
            entrypoint.main(['--installer-startup=1'])
            set_startup.assert_called_once_with(True)
            set_startup.reset_mock()
            entrypoint.main(['--installer-startup='])
            set_startup.assert_called_once_with(False)
            run_app.assert_not_called()

    def test_launch_without_options_does_not_change_startup(self):
        with patch.object(entrypoint, 'run_app') as run_app, \
                patch.object(entrypoint, 'set_startup_enabled') as set_startup:
            entrypoint.main([])
            run_app.assert_called_once_with()
            set_startup.assert_not_called()
