import ctypes
from string import Formatter
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from PIL import Image

from wd_autojoin import localization
from wd_autojoin.card_detection import detect_cards
from wd_autojoin.join_click import mouse_button_sender


class LocalizationTests(unittest.TestCase):
    def test_windows_ui_language_selects_russian_or_english(self):
        for language_id, expected in ((0x0419, 'ru'), (0x0819, 'ru'), (0x0409, 'en'),
                                      (0x0809, 'en'), (0x0425, 'en'), (0x1400, 'en'), (0, 'en')):
            with self.subTest(language_id=language_id):
                api = Mock(return_value=language_id)
                windll = SimpleNamespace(kernel32=SimpleNamespace(GetUserDefaultUILanguage=api))
                with patch.object(ctypes, 'windll', windll, create=True):
                    self.assertEqual(localization.system_language(), expected)
                self.assertEqual(api.argtypes, ())
                self.assertIs(api.restype, ctypes.c_ushort)

    def test_unavailable_windows_language_api_falls_back_to_english(self):
        with patch.object(ctypes, 'windll', SimpleNamespace(), create=True):
            self.assertEqual(localization.system_language(), 'en')
        api = Mock(side_effect=OSError('Language API unavailable'))
        windll = SimpleNamespace(kernel32=SimpleNamespace(GetUserDefaultUILanguage=api))
        with patch.object(ctypes, 'windll', windll, create=True):
            self.assertEqual(localization.system_language(), 'en')

    def test_catalogues_have_matching_keys_and_format_fields(self):
        english, russian = localization.MESSAGES['en'], localization.MESSAGES['ru']
        self.assertEqual(english.keys(), russian.keys())
        formatter = Formatter()
        values = dict(team='Green', attempts=16, seconds=3, modifier='Ctrl+Alt',
                      shortcut='Ctrl+Alt+F10', error='Example error')

        def fields(text):
            return {field for _, field, _, _ in formatter.parse(text) if field}

        for key in english:
            with self.subTest(key=key):
                self.assertEqual(fields(english[key]), fields(russian[key]))
                for language in ('en', 'ru'):
                    with patch.object(localization, 'LANGUAGE', language):
                        self.assertTrue(localization.tr(key, **values))

    def test_unsupported_language_and_missing_translation_use_english(self):
        with patch.object(localization, 'LANGUAGE', 'et'):
            self.assertEqual(localization.tr('stop_menu'), 'Stop')
        with patch.object(localization, 'LANGUAGE', 'ru'), \
                patch.dict(localization.MESSAGES['ru'], {}, clear=True):
            self.assertEqual(localization.tr('stop_menu'), 'Stop')

    def test_detection_and_input_errors_are_localized(self):
        for language, detection, input_error in (
            ('en', 'Cards not found', 'Windows rejected the click'),
            ('ru', 'Карточки не найдены', 'Windows не приняла клик'),
        ):
            with self.subTest(language=language), patch.object(localization, 'LANGUAGE', language):
                with self.assertRaisesRegex(ValueError, detection):
                    detect_cards(Image.new('RGB', (100, 100)), (50, 50))
                sender = mouse_button_sender(SimpleNamespace(SendInput=Mock(return_value=0)))
                with self.assertRaisesRegex(RuntimeError, input_error):
                    sender(True)


if __name__ == '__main__':
    unittest.main()
