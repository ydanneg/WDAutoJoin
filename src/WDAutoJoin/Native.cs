using System.ComponentModel;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;
using System.Text;

namespace WDAutoJoin;

internal static class Native
{
    internal const int KeyDown = 0x0100;
    internal const int SystemKeyDown = 0x0104;
    internal const int LeftButtonDown = 0x0201;
    internal const int MouseActivate = 0x0021;
    internal const int NoActivate = 3;
    internal const int LowLevelKeyboardHook = 13;
    internal const int LowLevelMouseHook = 14;
    internal const int OverlayStyle = 0x08000080; // WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW
    internal const nuint JoinInputMarker = 0x5744414A; // WDAJ in dwExtraInfo

    [StructLayout(LayoutKind.Sequential)]
    internal struct Rect
    {
        internal int Left, Top, Right, Bottom;

        internal readonly Rectangle ToRectangle() => Rectangle.FromLTRB(Left, Top, Right, Bottom);
    }

    [StructLayout(LayoutKind.Sequential)]
    internal struct MouseHookData
    {
        internal Point Position;
        internal uint MouseData, Flags, Time;
        internal nuint ExtraInfo;
    }

    // MOUSEINPUT is the largest member of INPUT's native union.
    [StructLayout(LayoutKind.Sequential)]
    internal struct MouseInput
    {
        internal int X, Y;
        internal uint MouseData, Flags, Time;
        internal nuint ExtraInfo;
    }

    [StructLayout(LayoutKind.Sequential)]
    internal struct Input
    {
        internal uint Type;
        internal MouseInput Mouse;
    }

    internal delegate nint Hook(int code, nint message, nint data);

    [DllImport("kernel32.dll")]
    internal static extern ushort GetUserDefaultUILanguage();

    [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    internal static extern nint GetModuleHandle(string? name);

    [DllImport("user32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    internal static extern nint SetWindowsHookEx(int id, Hook callback, nint module, uint thread);

    [DllImport("user32.dll")]
    internal static extern bool UnhookWindowsHookEx(nint hook);

    [DllImport("user32.dll")]
    internal static extern nint CallNextHookEx(nint hook, int code, nint message, nint data);

    [DllImport("user32.dll")]
    internal static extern nint GetForegroundWindow();

    [DllImport("user32.dll")]
    internal static extern bool SetForegroundWindow(nint window);

    [DllImport("user32.dll")]
    internal static extern bool IsWindow(nint window);

    [DllImport("user32.dll")]
    internal static extern bool IsIconic(nint window);

    [DllImport("user32.dll")]
    internal static extern short GetAsyncKeyState(int key);

    [DllImport("user32.dll", SetLastError = true)]
    private static extern bool GetClientRect(nint window, out Rect rect);

    [DllImport("user32.dll")]
    internal static extern bool GetWindowRect(nint window, out Rect rect);

    [DllImport("user32.dll", SetLastError = true)]
    private static extern bool ClientToScreen(nint window, ref Point point);

    [DllImport("user32.dll", SetLastError = true)]
    private static extern uint SendInput(uint count, in Input input, int size);

    [DllImport("user32.dll", SetLastError = true)]
    private static extern bool GetCursorPos(out Point point);

    [DllImport("user32.dll", SetLastError = true)]
    private static extern bool SetCursorPos(int x, int y);

    [DllImport("user32.dll", SetLastError = true)]
    internal static extern bool SetWindowDisplayAffinity(nint window, uint affinity);

    [DllImport("user32.dll")]
    internal static extern bool DestroyIcon(nint icon);

    [DllImport("user32.dll")]
    internal static extern nint WindowFromPoint(Point point);

    [DllImport("user32.dll")]
    internal static extern nint GetAncestor(nint window, uint flags);

    [DllImport("user32.dll", CharSet = CharSet.Unicode)]
    internal static extern int GetClassName(nint window, StringBuilder name, int count);

    [DllImport("user32.dll", SetLastError = true)]
    internal static extern nint CreatePopupMenu();

    [DllImport("user32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    internal static extern bool AppendMenu(nint menu, uint flags, nuint item, string text);

    [DllImport("user32.dll")]
    internal static extern bool DestroyMenu(nint menu);

    [DllImport("user32.dll")]
    internal static extern int TrackPopupMenuEx(nint menu, uint flags, int x, int y, nint owner, nint parameters);

    [DllImport("user32.dll", CharSet = CharSet.Unicode)]
    internal static extern bool PostMessage(nint window, uint message, nint wParam, nint lParam);

    internal static bool Down(Keys key) => GetAsyncKeyState((int)key) < 0;

    internal static Keys Modifiers()
    {
        Keys keys = Keys.None;
        if (Down(Keys.ControlKey))
            keys |= Keys.Control;
        if (Down(Keys.Menu))
            keys |= Keys.Alt;
        if (Down(Keys.ShiftKey))
            keys |= Keys.Shift;
        return keys;
    }

    internal static Rectangle ClientBounds(nint window)
    {
        Point origin = Point.Empty;
        if (!GetClientRect(window, out Rect rect) || !ClientToScreen(window, ref origin))
            throw new Win32Exception();
        return new Rectangle(origin, rect.ToRectangle().Size);
    }

    internal static Point CursorPosition()
    {
        if (!GetCursorPos(out Point position))
            throw new Win32Exception();
        return position;
    }

    internal static void MoveCursor(Point position)
    {
        if (!SetCursorPos(position.X, position.Y))
            throw new Win32Exception();
    }

    internal static Input ButtonInput(bool down) => new()
    {
        Mouse = new MouseInput { Flags = down ? 0x0002u : 0x0004u, ExtraInfo = JoinInputMarker }
    };

    internal static void SendButton(bool down)
    {
        Input input = ButtonInput(down);
        if (SendInput(1, in input, Marshal.SizeOf<Input>()) != 1)
            throw new InvalidOperationException(Texts.Get("input_rejected"));
    }

    internal static Bitmap Capture(Rectangle bounds)
    {
        var bitmap = new Bitmap(bounds.Width, bounds.Height, PixelFormat.Format24bppRgb);
        try
        {
            using Graphics graphics = Graphics.FromImage(bitmap);
            graphics.CopyFromScreen(bounds.Location, Point.Empty, bounds.Size);
            return bitmap;
        }
        catch
        {
            bitmap.Dispose();
            throw;
        }
    }
}
