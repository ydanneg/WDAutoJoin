using System.ComponentModel;
using System.Runtime.InteropServices;

namespace WarDogsSlotSpot;

internal sealed class InputHooks : IDisposable
{
    private readonly Native.Hook mouse;
    private readonly Native.Hook keyboard;
    private readonly nint mouseHandle;
    private readonly nint keyboardHandle;
    private readonly Action<Point> select;
    private readonly Action stop;

    internal Keys SelectionModifiers { get; private set; }
    internal Keys StopModifiers { get; private set; }
    internal Keys StopKey { get; private set; }

    internal InputHooks(AppSettings settings, Action<Point> select, Action stop)
    {
        this.select = select;
        this.stop = stop;
        UpdateShortcuts(settings);
        mouse = MouseHook;
        keyboard = KeyboardHook;
        nint module = Native.GetModuleHandle(null);
        mouseHandle = Native.SetWindowsHookEx(Native.LowLevelMouseHook, mouse, module, 0);
        if (mouseHandle == 0)
            throw new Win32Exception();
        keyboardHandle = Native.SetWindowsHookEx(Native.LowLevelKeyboardHook, keyboard, module, 0);
        if (keyboardHandle == 0)
        {
            var error = new Win32Exception();
            Native.UnhookWindowsHookEx(mouseHandle);
            throw error;
        }
    }

    internal void UpdateShortcuts(AppSettings settings)
    {
        SelectionModifiers = ParseModifiers(settings.SelectionModifier);
        StopModifiers = ParseModifiers(settings.StopShortcut);
        StopKey = Enum.Parse<Keys>(settings.StopShortcut.Split('+')[^1]);
    }

    private static Keys ParseModifiers(string shortcut)
    {
        Keys modifiers = Keys.None;
        foreach (string part in shortcut.Split('+'))
            modifiers |= part switch { "Ctrl" => Keys.Control, "Alt" => Keys.Alt, "Shift" => Keys.Shift, _ => Keys.None };
        return modifiers;
    }

    private nint MouseHook(int code, nint message, nint data)
    {
        if (code >= 0 && message == Native.LeftButtonDown && Native.Modifiers() == SelectionModifiers)
        {
            var input = Marshal.PtrToStructure<Native.MouseHookData>(data);
            if ((input.Flags & 1) == 0 || input.ExtraInfo != Native.JoinInputMarker)
                select(input.Position);
        }
        return Native.CallNextHookEx(mouseHandle, code, message, data);
    }

    private nint KeyboardHook(int code, nint message, nint data)
    {
        if (code >= 0 && (message == Native.KeyDown || message == Native.SystemKeyDown))
        {
            var key = (Keys)Marshal.ReadInt32(data);
            Keys pressedModifier = key switch
            {
                Keys.ControlKey or Keys.LControlKey or Keys.RControlKey => Keys.Control,
                Keys.Menu or Keys.LMenu or Keys.RMenu => Keys.Alt,
                Keys.ShiftKey or Keys.LShiftKey or Keys.RShiftKey => Keys.Shift,
                _ => Keys.None,
            };
            if (key == StopKey || (pressedModifier & StopModifiers) != 0)
            {
                // The hook runs before Windows updates async state for this event.
                // Compare both states to allow either key order without autorepeat.
                Keys previousModifiers = Native.Modifiers();
                bool wasStopKeyDown = Native.Down(StopKey);
                bool wasHeld = wasStopKeyDown && (previousModifiers & StopModifiers) == StopModifiers;
                bool isHeld = (wasStopKeyDown || key == StopKey)
                    && ((previousModifiers | pressedModifier) & StopModifiers) == StopModifiers;
                if (isHeld && !wasHeld)
                    stop();
            }
        }
        return Native.CallNextHookEx(keyboardHandle, code, message, data);
    }

    public void Dispose()
    {
        Native.UnhookWindowsHookEx(keyboardHandle);
        Native.UnhookWindowsHookEx(mouseHandle);
        GC.KeepAlive(keyboard);
        GC.KeepAlive(mouse);
    }
}
