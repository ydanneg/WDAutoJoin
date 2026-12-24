using System.Globalization;

namespace WardogsSlotSpot;

internal static class Texts
{
    private static readonly Dictionary<string, string> English = new()
    {
        ["team_blue"] = "Blue",
        ["team_red"] = "Red",
        ["team_green"] = "Green",
        ["off"] = "off",
        ["settings_menu"] = "Settings…",
        ["stop_menu"] = "Stop",
        ["quit_menu"] = "Exit",
        ["settings_title"] = "Settings",
        ["startup_label"] = "Start WARDOGS SlotSpot when I sign in",
        ["startup_managed"] = "Startup is controlled by Windows Settings or your administrator",
        ["startup_error"] = "Could not change Windows startup settings.\n\n{0}",
        ["stop_label"] = "Stop shortcut",
        ["advanced_settings"] = "Advanced settings",
        ["click_timing"] = "Click delays and randomization",
        ["delay_minimum"] = "From, ms",
        ["delay_maximum"] = "To, ms",
        ["delay_reaction"] = "Before clicking an available card",
        ["delay_hold"] = "Hold the mouse button",
        ["delay_release"] = "Return cursor after release",
        ["delay_retry"] = "Retry after button release",
        ["delay_help"] = "Equal values use a fixed delay. Different values choose a random delay within the range on each attempt. Up to 10,000 ms; hold and retry require at least 1 ms. The card is checked again before a delayed click.",
        ["delay_range_error"] = "{0}: the upper limit must be at least the lower limit.",
        ["reset_delays"] = "Reset delays",
        ["selection_label"] = "Select card",
        ["selection_shortcut"] = "{0}+LMB",
        ["save"] = "Save",
        ["banner_missing"] = "{0} · no cards ({1}) · {2} s",
        ["banner_ready"] = "{0} · available ({1}) · release keys",
        ["banner_delay"] = "{0} · waiting to click ({1})",
        ["banner_waiting"] = "{0} · waiting ({1}) · {2}",
        ["save_position_error"] = "Could not save banner position. See wardogsslotspot.log.",
        ["click_inside"] = "Click inside a card in the active game window.",
        ["window_changed"] = "The window changed. Select the card again.",
        ["notify_available"] = "{0} · card available. Release the keys and mouse button to click.",
        ["notify_waiting"] = "{0} · monitoring started. Press {1} to stop.",
        ["paused"] = "{0} · paused: return to the game",
        ["stopped_closed"] = "Stopped: game window closed.",
        ["stopped_resized"] = "Stopped: game window resized.",
        ["stopped_moved_click"] = "Stopped: window moved during a click.",
        ["stopped_missing"] = "Stopped: cards not visible for {0} s.",
        ["stopped_moved_capture"] = "Stopped: window moved during screen capture.",
        ["capture_error"] = "Could not capture the cards. Use borderless windowed mode.",
        ["screen_error"] = "Screen capture failed. See wardogsslotspot.log.",
        ["cards_not_found"] = "Cards not found. Open faction selection and click inside a card.",
        ["input_rejected"] = "Windows rejected the click. Check the game and WARDOGS SlotSpot permissions.",
        ["click_in_progress"] = "A join click is already in progress.",
        ["save_settings_error"] = "Could not save settings.\n\n{0}",
        ["command_error"] = "Could not complete the action.\n\n{0}",
        ["application_error"] = "WARDOGS SlotSpot encountered an error.\n\n{0}",
    };

    private static readonly Dictionary<string, string> Russian = new()
    {
        ["team_blue"] = "Синяя",
        ["team_red"] = "Красная",
        ["team_green"] = "Зелёная",
        ["off"] = "выключен",
        ["settings_menu"] = "Настройки…",
        ["stop_menu"] = "Остановить",
        ["quit_menu"] = "Выход",
        ["settings_title"] = "Настройки",
        ["startup_label"] = "Запускать WARDOGS SlotSpot при входе в Windows",
        ["startup_managed"] = "Автозапуск управляется настройками Windows или администратором",
        ["startup_error"] = "Не удалось изменить параметры автозагрузки Windows.\n\n{0}",
        ["stop_label"] = "Горячая клавиша остановки",
        ["advanced_settings"] = "Дополнительные настройки",
        ["click_timing"] = "Задержки и рандомизация нажатий",
        ["delay_minimum"] = "От, мс",
        ["delay_maximum"] = "До, мс",
        ["delay_reaction"] = "Перед кликом по доступной карточке",
        ["delay_hold"] = "Удержание кнопки мыши",
        ["delay_release"] = "Возврат курсора после отпускания",
        ["delay_retry"] = "Повтор после отпускания кнопки",
        ["delay_help"] = "Одинаковые значения — фиксированная задержка. Разные — случайная задержка в диапазоне при каждой попытке. До 10 000 мс; удержание и повтор — от 1 мс. Перед отложенным кликом карточка проверяется ещё раз.",
        ["delay_range_error"] = "{0}: верхняя граница должна быть не меньше нижней.",
        ["reset_delays"] = "Сбросить задержки",
        ["selection_label"] = "Выбор карточки",
        ["selection_shortcut"] = "{0}+ЛКМ",
        ["save"] = "Сохранить",
        ["banner_missing"] = "{0} · нет карточек ({1}) · {2} с",
        ["banner_ready"] = "{0} · доступна ({1}) · отпустите клавиши",
        ["banner_delay"] = "{0} · ожидание клика ({1})",
        ["banner_waiting"] = "{0} · ожидание ({1}) · {2}",
        ["save_position_error"] = "Не удалось сохранить положение баннера. См. wardogsslotspot.log.",
        ["click_inside"] = "Нажмите внутри карточки в активном окне игры.",
        ["window_changed"] = "Окно изменилось. Нажмите на карточку ещё раз.",
        ["notify_available"] = "{0} · карточка доступна. Отпустите клавиши и кнопку мыши для клика.",
        ["notify_waiting"] = "{0} · ожидание начато. {1} — остановить.",
        ["paused"] = "{0} · пауза: вернитесь в игру",
        ["stopped_closed"] = "Остановлено: окно игры закрыто.",
        ["stopped_resized"] = "Остановлено: размер окна изменился.",
        ["stopped_moved_click"] = "Остановлено: окно переместилось во время клика.",
        ["stopped_missing"] = "Остановлено: карточки не видны уже {0} с.",
        ["stopped_moved_capture"] = "Остановлено: окно переместилось во время чтения экрана.",
        ["capture_error"] = "Не удалось прочитать карточки. Откройте игру в оконном режиме без рамки.",
        ["screen_error"] = "Ошибка чтения экрана. См. wardogsslotspot.log.",
        ["cards_not_found"] = "Карточки не найдены. Откройте выбор фракции и нажмите внутри карточки.",
        ["input_rejected"] = "Windows не приняла клик. Проверьте права запуска игры и WARDOGS SlotSpot.",
        ["click_in_progress"] = "Клик для входа уже выполняется.",
        ["save_settings_error"] = "Не удалось сохранить настройки.\n\n{0}",
        ["command_error"] = "Не удалось выполнить действие.\n\n{0}",
        ["application_error"] = "Ошибка WARDOGS SlotSpot.\n\n{0}",
    };

    internal static bool IsRussian { get; } = IsRussianLanguage(Native.GetUserDefaultUILanguage());

    internal static bool IsRussianLanguage(ushort language) => (language & 0x3ff) == 0x19;

    internal static string Get(string key, params object[] values)
    {
        string message = IsRussian ? Russian.GetValueOrDefault(key) ?? English[key] : English[key];
        return string.Format(CultureInfo.InvariantCulture, message, values);
    }

    internal static string Team(int team) => Get(team switch
    {
        0 => "team_blue",
        1 => "team_red",
        _ => "team_green",
    });
}
