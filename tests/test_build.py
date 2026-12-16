import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.build import msi_version, parse_version, version_info


class ReleaseVersionTests(unittest.TestCase):
    def test_release_tag_supplies_numeric_and_string_versions(self):
        from PyInstaller.utils.win32.versioninfo import load_version_info_from_text_file

        with TemporaryDirectory() as folder:
            path = Path(folder) / 'version-info.txt'
            path.write_text(version_info('v0.0.1'), encoding='utf-8')
            resource = load_version_info_from_text_file(str(path))
        self.assertEqual(resource.ffi.fileVersionMS, 0)
        self.assertEqual(resource.ffi.fileVersionLS, 1 << 16)
        self.assertEqual(resource.ffi.productVersionLS, 1 << 16)
        strings = resource.kids[0].kids[0].kids
        values = {item.name: item.val for item in strings}
        self.assertEqual(values['FileVersion'], '0.0.1')
        self.assertEqual(values['ProductVersion'], '0.0.1')
        self.assertEqual(values['OriginalFilename'], 'WDAutoJoin.exe')
        self.assertEqual(values['ProductName'], 'WDAutoJoin')
        self.assertEqual(values['FileDescription'], 'WDAutoJoin')

    def test_versions_with_or_without_v_prefix(self):
        self.assertEqual(parse_version('v0.0.1'), (0, 0, 1))
        self.assertEqual(parse_version('12.34.56'), (12, 34, 56))

    def test_msi_version_uses_windows_installer_limits(self):
        self.assertEqual(msi_version('v255.255.65535'), '255.255.65535')
        for tag in ('v256.0.0', 'v0.256.0'):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                msi_version(tag)

    def test_rejects_malformed_or_unsupported_release_versions(self):
        for tag in ('v0.0', 'v01.0.1', 'v0.0.1-beta', 'v65536.0.0',
                    'main', 'v0.0.1\n', 'v0.0.1;echo bad'):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                parse_version(tag)


if __name__ == '__main__':
    unittest.main()
