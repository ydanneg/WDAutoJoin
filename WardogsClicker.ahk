#Requires AutoHotkey v2.0
#SingleInstance Force
#MaxThreads 1

CoordMode "Mouse", "Screen"
CoordMode "Pixel", "Screen"
CoordMode "ToolTip", "Screen"
SendMode "Event"

settings := A_ScriptDir "\WardogsClicker.ini"
teamNames := ["Синяя", "Красная", "Зелёная"]
teamIcons := ["🔵", "🔴", "🟢"]
; Approximate emblem colors from the screenshots. The dark blue sample
; is estimated from the dimming visible on the red and green emblems.
presets := [
    {dark: 0x15344A, bright: 0x4AADE2},
    {dark: 0x471711, bright: 0xF24A37},
    {dark: 0x0B351B, bright: 0x1BD24C}
]
savedTeam := IniRead(settings, "General", "LastTeam", "1")
team := savedTeam ~= "^[1-3]$" ? Integer(savedTeam) : 1
watch := 0

^!F1::Choose(1)
^!F2::Choose(2)
^!F3::Choose(3)
^!F6::ToggleWatch()
^!F7::RecordPoint()
^!F8::RecordAvailable()
^!F9::RecordPoint(true)
^!LButton::LearnFromClick()

Choose(index) {
    global team, teamNames, teamIcons
    StopWatching()
    team := index
    TrayTip teamIcons[team] " " teamNames[team], "Wardogs Clicker"
}

RecordPoint(usePreset := false) {
    global team, presets
    StopWatching()
    try {
        hwnd := WinGetID("A")
        MouseGetPos &x, &y
        color := usePreset ? presets[team].dark : PixelGetColor(x, y)
        ready := usePreset ? presets[team].bright : ""
        SavePoint(team, hwnd, x, y, color, ready)
        if usePreset {
            TrayTip "Точка и цвета сохранены. Ctrl+Alt+F6 запускает ожидание.", "Wardogs Clicker"
        } else {
            TrayTip "Точка сохранена. Когда появится место, нажмите Ctrl+Alt+F8.", "Wardogs Clicker"
        }
    } catch as err {
        TrayTip err.Message, "Wardogs Clicker"
    }
}

LearnFromClick() {
    global settings, team, teamNames, teamIcons, presets
    StopWatching()
    try {
        hwnd := WinGetID("A")
        MouseGetPos &x, &y, &underCursor
        if underCursor != hwnd
            throw Error("Кликните по яркой эмблеме в активном окне игры.")

        color := PixelGetColor(x, y)
        bestDistance := 80 ** 2
        selected := 0
        for index, preset in presets {
            distance := ColorDistance(color, preset.bright)
            if distance < bestDistance {
                bestDistance := distance
                selected := index
            }
        }
        if !selected
            throw Error("Цвет не распознан. Кликните по сплошной яркой части эмблемы.")

        SavePoint(selected, hwnd, x, y, presets[selected].dark, color)
        IniWrite selected, settings, "General", "LastTeam"
        team := selected
        if WinActive("ahk_id " hwnd)
            SendEvent "{Click " x " " y "}"
        TrayTip teamIcons[team] " " teamNames[team] " сохранена. Ctrl+Alt+F6 запускает ожидание.",
            "Wardogs Clicker"
    } catch as err {
        TrayTip err.Message, "Wardogs Clicker"
    }
}

SavePoint(index, hwnd, x, y, unavailable, ready) {
    global settings
    title := "ahk_id " hwnd
    exe := WinGetProcessName(title)
    WinGetClientPos &left, &top, &width, &height, title
    if x < left || x >= left + width || y < top || y >= top + height
        throw Error("Наведите курсор на кнопку команды в игре.")
    section := "Team" index
    ; An empty Ready value invalidates the previous calibration.
    IniWrite "", settings, section, "Ready"
    IniWrite Format("{}|{}|{}|{}|{}|{}", exe, width, height, x-left, y-top, unavailable),
        settings, section, "Point"
    IniWrite ready, settings, section, "Ready"
}

RecordAvailable() {
    global settings, team
    StopWatching()
    try {
        point := LoadPoint()
        hwnd := WinGetID("A")
        if !Locate(point, hwnd, &left, &top)
            throw Error("Откройте игру с тем же размером окна, что при Ctrl+Alt+F7.")
        color := PixelGetColor(left + point.x, top + point.y)
        if Abs(Brightness(color) - Brightness(point.unavailable)) < 12
            throw Error("Разница яркости мала. Выберите более контрастный пиксель через Ctrl+Alt+F7.")
        IniWrite color, settings, "Team" team, "Ready"
        TrayTip "Калибровка сохранена. Ctrl+Alt+F6 запускает ожидание.", "Wardogs Clicker"
    } catch as err {
        TrayTip err.Message, "Wardogs Clicker"
    }
}

LoadPoint() {
    global settings, team
    fields := StrSplit(IniRead(settings, "Team" team, "Point", ""), "|")
    if fields.Length != 6
        throw Error("Сначала обучите кликер через Ctrl+Alt+ЛКМ по яркой эмблеме.")
    return {exe: fields[1], width: Integer(fields[2]), height: Integer(fields[3]),
        x: Integer(fields[4]), y: Integer(fields[5]), unavailable: Integer(fields[6])}
}

Locate(point, hwnd, &left, &top) {
    title := "ahk_id " hwnd
    if !WinActive(title) || WinGetProcessName(title) != point.exe
        return false
    WinGetClientPos &left, &top, &width, &height, title
    return width = point.width && height = point.height
}

ToggleWatch() {
    global settings, team, watch
    if watch {
        StopWatching()
        return
    }
    try {
        point := LoadPoint()
        ready := IniRead(settings, "Team" team, "Ready", "")
        if ready = ""
            throw Error("Сначала сохраните цвет свободного места через Ctrl+Alt+F8.")
        point.ready := Integer(ready)
        hwnd := WinGetID("A")
        if !Locate(point, hwnd, &left, &top)
            throw Error("Активируйте окно игры с откалиброванным размером.")
        inactiveBrightness := Brightness(point.unavailable)
        readyBrightness := Brightness(point.ready)
        point.threshold := (inactiveBrightness + readyBrightness) / 2
        point.direction := readyBrightness > inactiveBrightness ? 1 : -1
        point.colorTolerance := Min(45 ** 2, ColorDistance(point.ready, point.unavailable) / 4)
        point.hwnd := hwnd
        point.matches := 0
        point.afterClick := false
        point.unavailableMatches := 0
        point.dimTolerance := Min(point.colorTolerance, Max(12 ** 2,
            ColorDistance(point.unavailable, 0) / 4))
        watch := point
        SetTimer CheckPixel, 60
    } catch as err {
        TrayTip err.Message, "Wardogs Clicker"
    }
}

CheckPixel() {
    global watch, team, teamNames, teamIcons
    try {
        if !Locate(watch, watch.hwnd, &left, &top) {
            StopWatching()
            return
        }
        x := left + watch.x
        y := top + watch.y
        color := PixelGetColor(x, y)
        available := IsAvailable(watch, color)
        unavailable := watch.direction * (Brightness(color) - watch.threshold) < 0
            && ColorDistance(color, watch.unavailable) <= watch.dimTolerance

        if !available && !unavailable {
            StopWatching()
            return
        }

        if watch.afterClick {
            watch.unavailableMatches := unavailable ? watch.unavailableMatches + 1 : 0
            if watch.unavailableMatches >= 2
                watch.afterClick := false
        } else {
            watch.matches := available ? watch.matches + 1 : 0
            if watch.matches >= 3 && WinActive("ahk_id " watch.hwnd) {
                watch.afterClick := true
                watch.matches := 0
                watch.unavailableMatches := 0
                MouseGetPos &oldX, &oldY
                Click x, y
                MouseMove oldX, oldY, 0
            }
        }
        ; Put the tooltip on the opposite side of the sample.
        indicatorX := watch.x < watch.width / 2 ? left + watch.width - 190 : left + 12
        indicatorY := watch.y < watch.height / 2 ? top + watch.height - 42 : top + 12
        status := watch.afterClick ? " Проверяю · " : " Жду · "
        ToolTip teamIcons[team] status teamNames[team], indicatorX, indicatorY
    } catch {
        StopWatching()
        TrayTip "Ожидание остановлено. Не удалось прочитать пиксель игры.", "Wardogs Clicker"
    }
}

StopWatching() {
    global watch
    SetTimer CheckPixel, 0
    watch := 0
    ToolTip
}

IsAvailable(point, color) {
    return point.direction * (Brightness(color) - point.threshold) > 0
        && ColorDistance(color, point.ready) <= point.colorTolerance
}

Brightness(color) {
    return (299 * ((color >> 16) & 255) + 587 * ((color >> 8) & 255)
        + 114 * (color & 255)) / 1000
}

ColorDistance(a, b) {
    return (((a >> 16) & 255) - ((b >> 16) & 255)) ** 2
        + (((a >> 8) & 255) - ((b >> 8) & 255)) ** 2
        + ((a & 255) - (b & 255)) ** 2
}
