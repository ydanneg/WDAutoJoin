using System.ComponentModel;
using System.Text;

namespace WardogsSlotSpot;

internal sealed class TrayMenu : NativeWindow, IDisposable
{
    internal int Show(bool monitoring)
    {
        // A native popup needs a top-level owner to dismiss when another window activates.
        if (Handle == 0)
            CreateHandle(new CreateParams { Caption = $"{Program.AppName} tray menu" });

        Point cursor = Native.CursorPosition();
        Screen screen = Screen.FromPoint(cursor);
        var (position, right, bottom) = Anchor(cursor, screen.Bounds, screen.WorkingArea, TaskbarAt(cursor));

        nint menu = Native.CreatePopupMenu();
        if (menu == 0)
            throw new Win32Exception();
        try
        {
            if (!Native.AppendMenu(menu, 0, 1, Texts.Get("settings_menu"))
                || !Native.AppendMenu(menu, monitoring ? 0u : 1u, 2, Texts.Get("stop_menu")) // MF_GRAYED while idle.
                || !Native.AppendMenu(menu, 0, 3, Texts.Get("quit_menu")))
                throw new Win32Exception();

            uint flags = 0x100; // TPM_RETURNCMD
            if (right)
                flags |= 0x008; // TPM_RIGHTALIGN
            if (bottom)
                flags |= 0x020; // TPM_BOTTOMALIGN
            Native.SetForegroundWindow(Handle);
            return Native.TrackPopupMenuEx(menu, flags, position.X, position.Y, Handle, 0);
        }
        finally
        {
            Native.PostMessage(Handle, 0, 0, 0); // WM_NULL lets the menu dismiss on the next invocation.
            Native.DestroyMenu(menu);
        }
    }

    public void Dispose()
    {
        if (Handle != 0)
            DestroyHandle();
    }

    private static Rectangle? TaskbarAt(Point point)
    {
        nint root = Native.GetAncestor(Native.WindowFromPoint(point), 2); // GA_ROOT
        var name = new StringBuilder(64);
        if (Native.GetClassName(root, name, name.Capacity) > 0
            && name.ToString() is "Shell_TrayWnd" or "Shell_SecondaryTrayWnd"
            && Native.GetWindowRect(root, out var bounds))
            return bounds.ToRectangle();
        return null;
    }

    internal static (Point Position, bool Right, bool Bottom) Anchor(Point cursor, Rectangle monitor,
        Rectangle work, Rectangle? taskbar)
    {
        int left = work.Left, top = work.Top, right = work.Right, bottom = work.Bottom;
        // A visible auto-hidden taskbar may not reduce the monitor's work area.
        if (taskbar is { } bar)
        {
            if (bar.Width >= bar.Height)
            {
                if (bar.Top + bar.Bottom < monitor.Top + monitor.Bottom)
                    top = Math.Max(top, bar.Bottom);
                else
                    bottom = Math.Min(bottom, bar.Top);
            }
            else if (bar.Left + bar.Right < monitor.Left + monitor.Right)
                left = Math.Max(left, bar.Right);
            else
                right = Math.Min(right, bar.Left);
        }
        int x = Math.Min(Math.Max(cursor.X, left), right);
        int y = Math.Min(Math.Max(cursor.Y, top), bottom);
        return (new Point(x, y), 2 * x >= left + right, 2 * y >= top + bottom);
    }
}
