import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from wd_autojoin.app import settings_path


class SettingsMigrationTests(unittest.TestCase):
    def test_existing_shortcuts_and_banner_position_are_preserved(self):
        with TemporaryDirectory() as appdata:
            old = Path(appdata) / 'WardogsClicker' / 'settings.json'
            old.parent.mkdir()
            saved = {'stop_shortcut': 'Ctrl+Shift+F12',
                     'selection_modifier': 'Alt+Shift', 'overlay_offset': [-350, 700]}
            old.write_text(json.dumps(saved), encoding='utf-8')
            current = settings_path(appdata)
            self.assertEqual(current.parent.name, 'WDAutoJoin')
            self.assertEqual(json.loads(current.read_text(encoding='utf-8')), saved)
            self.assertTrue(old.exists())
            # Later launches must keep changes saved by the renamed app.
            saved['overlay_offset'] = [25, 50]
            current.write_text(json.dumps(saved), encoding='utf-8')
            self.assertEqual(settings_path(appdata), current)
            self.assertEqual(json.loads(current.read_text(encoding='utf-8')), saved)

    def test_fresh_install_creates_settings_directory(self):
        with TemporaryDirectory() as appdata:
            current = settings_path(appdata)
            self.assertTrue(current.parent.is_dir())
            self.assertFalse(current.exists())


if __name__ == '__main__':
    unittest.main()
