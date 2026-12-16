"""English and Russian UI text, selected from the Windows display language."""
import ctypes


def system_language():
    """Use Russian for any Russian UI locale; otherwise fall back to English."""
    try:
        get_language = ctypes.windll.kernel32.GetUserDefaultUILanguage
        get_language.argtypes = ()
        get_language.restype = ctypes.c_ushort
        # A LANGID's low ten bits identify its primary language (Russian = 0x19).
        return "ru" if get_language() & 0x3ff == 0x19 else "en"
    except (AttributeError, OSError):
        return "en"


LANGUAGE = system_language()

MESSAGES = {
    "en": {
        "team_blue": "Blue",
        "team_red": "Red",
        "team_green": "Green",
        "off": "off",
        "settings_menu": "Settings…",
        "stop_menu": "Stop",
        "quit_menu": "Exit",
        "settings_title": "Settings",
        "startup_label": "Start WDAutoJoin when I sign in",
        "startup_error": "Could not change Windows startup settings.\n\n{error}",
        "stop_label": "Stop monitoring",
        "selection_label": "Select card",
        "selection_shortcut": "{modifier}+LMB",
        "save": "Save",
        "banner_missing": "{team} · no cards ({attempts}) · {seconds} s",
        "banner_ready": "{team} · available ({attempts}) · release keys",
        "banner_waiting": "{team} · waiting ({attempts}) · {shortcut}",
        "save_position_error": "Could not save banner position. See wdautojoin.log.",
        "click_inside": "Click inside a card in the active game window.",
        "window_changed": "The window changed. Select the card again.",
        "notify_available": "{team} · card available. Release the keys and mouse button to click.",
        "notify_waiting": "{team} · monitoring started. Press {shortcut} to stop.",
        "paused": "{team} · paused: return to the game",
        "stopped_closed": "Stopped: game window closed.",
        "stopped_resized": "Stopped: game window resized.",
        "stopped_moved_click": "Stopped: window moved during a click.",
        "stopped_missing": "Stopped: cards not visible for {seconds:g} s.",
        "stopped_moved_capture": "Stopped: window moved during screen capture.",
        "capture_error": "Could not capture the cards. Use borderless windowed mode.",
        "screen_error": "Screen capture failed. See wdautojoin.log.",
        "cards_not_found": "Cards not found. Open faction selection and click inside a card.",
        "input_rejected": "Windows rejected the click. Check the game and WDAutoJoin permissions.",
        "click_in_progress": "A join click is already in progress.",
        "save_settings_error": "Could not save settings.\n\n{error}",
        "command_error": "Could not complete the action.\n\n{error}",
        "application_error": "WDAutoJoin encountered an error.\n\n{error}",
    },
    "ru": {
        "team_blue": "Синяя",
        "team_red": "Красная",
        "team_green": "Зелёная",
        "off": "выключен",
        "settings_menu": "Настройки…",
        "stop_menu": "Остановить",
        "quit_menu": "Выход",
        "settings_title": "Настройки",
        "startup_label": "Запускать WDAutoJoin при входе в Windows",
        "startup_error": "Не удалось изменить параметры автозагрузки Windows.\n\n{error}",
        "stop_label": "Остановка",
        "selection_label": "Выбор карточки",
        "selection_shortcut": "{modifier}+ЛКМ",
        "save": "Сохранить",
        "banner_missing": "{team} · нет карточек ({attempts}) · {seconds} с",
        "banner_ready": "{team} · доступна ({attempts}) · отпустите клавиши",
        "banner_waiting": "{team} · ожидание ({attempts}) · {shortcut}",
        "save_position_error": "Не удалось сохранить положение баннера. См. wdautojoin.log.",
        "click_inside": "Нажмите внутри карточки в активном окне игры.",
        "window_changed": "Окно изменилось. Нажмите на карточку ещё раз.",
        "notify_available": "{team} · карточка доступна. Отпустите клавиши и кнопку мыши для клика.",
        "notify_waiting": "{team} · ожидание начато. {shortcut} — остановить.",
        "paused": "{team} · пауза: вернитесь в игру",
        "stopped_closed": "Остановлено: окно игры закрыто.",
        "stopped_resized": "Остановлено: размер окна изменился.",
        "stopped_moved_click": "Остановлено: окно переместилось во время клика.",
        "stopped_missing": "Остановлено: карточки не видны уже {seconds:g} с.",
        "stopped_moved_capture": "Остановлено: окно переместилось во время чтения экрана.",
        "capture_error": "Не удалось прочитать карточки. Откройте игру в оконном режиме без рамки.",
        "screen_error": "Ошибка чтения экрана. См. wdautojoin.log.",
        "cards_not_found": "Карточки не найдены. Откройте выбор фракции и нажмите внутри карточки.",
        "input_rejected": "Windows не приняла клик. Проверьте права запуска игры и WDAutoJoin.",
        "click_in_progress": "Клик для входа уже выполняется.",
        "save_settings_error": "Не удалось сохранить настройки.\n\n{error}",
        "command_error": "Не удалось выполнить действие.\n\n{error}",
        "application_error": "Ошибка WDAutoJoin.\n\n{error}",
    },
}


def tr(key, **values):
    """Translate a message, using English if the language or translation is missing."""
    english = MESSAGES["en"]
    message = MESSAGES.get(LANGUAGE, english).get(key, english[key])
    return message.format(**values)
