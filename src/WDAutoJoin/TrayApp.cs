using System.Diagnostics;
using System.Drawing.Imaging;
using System.Text.Json;

namespace WDAutoJoin;

internal sealed class TrayApp : ApplicationContext
{
    private sealed record Selection(nint Window, Rectangle Bounds, Point Position, Bitmap Image) : IDisposable
    {
        public void Dispose() => Image.Dispose();
    }

    private readonly string settingsPath;
    private readonly Control dispatcher = new();
    private readonly Banner banner = new();
    private readonly NotifyIcon tray = new();
    private readonly TrayMenu menu = new();
    private readonly Icon idleIcon = MakeIcon(Color.FromArgb(135, 135, 135));
    private readonly Icon[] teamIcons = BuildConfig.TeamColors.Select(MakeIcon).ToArray();
    private readonly WindowsGameScreen screen = new();
    private readonly System.Threading.Timer monitorTimer;
    private AppSettings settings = AppSettings.Defaults;
    private InputHooks? hooks;
    private SettingsForm? settingsWindow;
    private GameMonitor? monitor;
    private Point? dragOrigin;
    private readonly Queue<Selection> pendingSelections = new();
    private volatile bool disposed;

    internal TrayApp(string settingsPath)
    {
        this.settingsPath = settingsPath;
        try
        {
            settings = AppSettings.Load(settingsPath);
        }
        catch (Exception error) when (error is IOException or UnauthorizedAccessException or JsonException)
        {
            Program.Log(error);
        }

        _ = dispatcher.Handle;
        monitorTimer = new System.Threading.Timer(_ => Post(Poll));
        tray.Icon = idleIcon;
        SetTrayText(Texts.Get("off"));
        tray.MouseUp += (_, e) =>
        {
            if (e.Button == MouseButtons.Right)
                RunCommand(OpenTrayMenu);
        };
        banner.MouseDown += StartDrag;
        banner.MouseMove += (_, _) => DragBanner();
        banner.MouseUp += (_, e) =>
        {
            if (e.Button == MouseButtons.Left)
                FinishDrag();
        };
    }

    internal void Start()
    {
        // The hooks run on the UI message loop. Capture synchronously at
        // button-down before passing the gesture on, but defer detection.
        hooks = new InputHooks(settings, CaptureSelection, () => Post(() => Stop()));
        tray.Visible = true;
    }

    private void CaptureSelection(Point cursor)
    {
        if (banner.Visible && banner.Bounds.Contains(cursor))
            return;
        try
        {
            nint window = Native.GetForegroundWindow();
            Rectangle bounds = screen.ClientBounds(window);
            if (!bounds.Contains(cursor))
                throw new ArgumentException(Texts.Get("click_inside"));

            var position = new Point(cursor.X - bounds.X, cursor.Y - bounds.Y);
            Bitmap image = screen.Capture(bounds);
            pendingSelections.Enqueue(new Selection(window, bounds, position, image));
            Post(() => RunCommand(SelectCard));
        }
        catch (Exception error)
        {
            Post(() =>
            {
                Program.Log(error);
                Notify(Texts.Get("capture_error"));
            });
        }
    }

    private void SelectCard()
    {
        using Selection selection = pendingSelections.Dequeue();

        Stop();
        CheckSelectionWindow(selection);
        CardLayout layout = CardDetection.Detect(selection.Image, selection.Position);
        CheckSelectionWindow(selection);
        int team = layout.TeamAt(selection.Position);
        var watch = new CardWatch(selection.Window, team, layout, selection.Image, selection.Position);
        var click = new JoinClick(Native.CursorPosition, Native.MoveCursor, Native.SendButton, Now);
        monitor = new GameMonitor(watch, screen, click, Now, banner.Hide);
        tray.Icon = teamIcons[team];
        ShowWatch(monitor);
        if (watch.Ready)
        {
            Notify(Texts.Get("notify_available", Texts.Team(team)));
            Poll();
        }
        else
        {
            Notify(Texts.Get("notify_waiting", Texts.Team(team), settings.StopShortcut));
            SchedulePoll();
        }
    }

    private void CheckSelectionWindow(Selection selection)
    {
        if (Native.GetForegroundWindow() != selection.Window || screen.ClientBounds(selection.Window) != selection.Bounds)
            throw new InvalidOperationException(Texts.Get("window_changed"));
    }

    private static double Now() => Stopwatch.GetTimestamp() / (double)Stopwatch.Frequency;

    private void Poll()
    {
        if (monitor is not { } current)
            return;
        try
        {
            switch (current.Tick(dragOrigin.HasValue))
            {
                case MonitorState.Show:
                    ShowWatch(current);
                    break;
                case MonitorState.Paused:
                    dragOrigin = null;
                    banner.Hide();
                    SetTrayText(Texts.Get("paused", Texts.Team(current.Watch.Team)));
                    break;
                case MonitorState.Dragging:
                    // A non-activating window may stop receiving drag events
                    // when the pointer outruns it. Follow the held button anyway.
                    if (Native.Down(Keys.LButton))
                        DragBanner();
                    else
                        FinishDrag();
                    break;
                case MonitorState.Closed:
                    Stop(Texts.Get("stopped_closed"));
                    break;
                case MonitorState.Resized:
                    Stop(Texts.Get("stopped_resized"));
                    break;
                case MonitorState.MovedDuringClick:
                    Stop(Texts.Get("stopped_moved_click"));
                    break;
                case MonitorState.MovedDuringCapture:
                    Stop(Texts.Get("stopped_moved_capture"));
                    break;
                case MonitorState.Missing:
                    Stop(Texts.Get("stopped_missing", BuildConfig.DisappearTimeoutSeconds));
                    break;
            }
        }
        catch (Exception error)
        {
            Program.Log(error);
            Stop(Texts.Get("screen_error"));
        }
        if (monitor is not null)
            SchedulePoll();
    }

    // One-shot scheduling avoids a backlog of stale samples if capture is slow.
    private void SchedulePoll() => monitorTimer.Change(BuildConfig.PollIntervalMs, Timeout.Infinite);

    private void Stop(string? reason = null)
    {
        monitorTimer.Change(Timeout.Infinite, Timeout.Infinite);
        if (monitor is not null)
        {
            monitor.CancelClick();
            monitor = null;
            banner.Hide();
            dragOrigin = null;
            tray.Icon = idleIcon;
            SetTrayText(Texts.Get("off"));
        }
        if (reason is not null)
        {
            SetTrayText(reason);
            Notify(reason);
        }
    }

    private void ShowWatch(GameMonitor current)
    {
        CardWatch watch = current.Watch;
        string team = Texts.Team(watch.Team);
        string status = watch.MissingSince.HasValue
            ? Texts.Get("banner_missing", team, current.Attempts, Math.Ceiling(watch.Remaining))
            : watch.Ready
                ? Texts.Get("banner_ready", team, current.Attempts)
                : Texts.Get("banner_waiting", team, current.Attempts, settings.StopShortcut);
        banner.SetStatus(BuildConfig.TeamColors[watch.Team], status);
        SetTrayText(status);
        Rectangle bounds = screen.ClientBounds(watch.Window);
        banner.Place(Banner.Position(bounds, watch.CaptureBox, settings.OverlayOffset));
    }

    private void StartDrag(object? sender, MouseEventArgs e)
    {
        if (e.Button != MouseButtons.Left || monitor is null)
            return;
        dragOrigin = e.Location;
        banner.Capture = true;
        monitor.Watch.Pause();
    }

    private void DragBanner()
    {
        if (dragOrigin is not { } origin)
            return;
        Point cursor = Cursor.Position;
        banner.Place(new Point(cursor.X - origin.X, cursor.Y - origin.Y));
    }

    private void FinishDrag()
    {
        if (dragOrigin is null)
            return;
        try
        {
            DragBanner();
            if (monitor is not null)
            {
                Rectangle bounds = screen.ClientBounds(monitor.Watch.Window);
                var offset = new Point(banner.Left - bounds.Left, banner.Top - bounds.Top);
                AppSettings updated = settings with { OverlayOffset = offset };
                updated.Save(settingsPath);
                settings = updated;
            }
        }
        catch (Exception error)
        {
            Program.Log(error);
            Notify(Texts.Get("save_position_error"));
        }
        finally
        {
            dragOrigin = null;
            banner.Capture = false;
        }
    }

    private void OpenTrayMenu()
    {
        switch (menu.Show())
        {
            case 1: ShowSettings(); break;
            case 2: Stop(); break;
            case 3: ExitThread(); break;
        }
    }

    private void ShowSettings()
    {
        if (settingsWindow is not null)
        {
            settingsWindow.Activate();
            return;
        }
        Stop();
        settingsWindow = new SettingsForm(settings, updated =>
        {
            updated = updated with { OverlayOffset = settings.OverlayOffset };
            updated.Save(settingsPath);
            settings = updated;
            hooks!.UpdateShortcuts(updated);
        });
        settingsWindow.FormClosed += (_, _) => settingsWindow = null;
        settingsWindow.Show();
    }

    private void RunCommand(Action action)
    {
        try
        {
            action();
        }
        catch (Exception error)
        {
            Program.Log(error);
            Notify(Texts.Get("command_error", error.Message));
        }
    }

    private void Post(Action action)
    {
        if (disposed)
            return;
        try
        {
            dispatcher.BeginInvoke(action);
        }
        catch (InvalidOperationException) when (disposed)
        {
            // A timer callback can be queued as the tray app exits.
        }
    }

    private void SetTrayText(string status)
    {
        string text = $"WDAutoJoin · {status}";
        if (text.Length > 127)
            text = text[..127];
        if (tray.Text != text)
            tray.Text = text;
    }

    private void Notify(string text) => tray.ShowBalloonTip(3000, "WDAutoJoin", text, ToolTipIcon.None);

    private static Icon MakeIcon(Color color)
    {
        using var bitmap = new Bitmap(32, 32, PixelFormat.Format32bppArgb);
        using Graphics graphics = Graphics.FromImage(bitmap);
        using var brush = new SolidBrush(color);
        graphics.FillEllipse(brush, 4, 4, 24, 24);
        nint handle = bitmap.GetHicon();
        try
        {
            using Icon icon = Icon.FromHandle(handle);
            return (Icon)icon.Clone();
        }
        finally
        {
            Native.DestroyIcon(handle);
        }
    }

    protected override void Dispose(bool disposing)
    {
        if (disposing && !disposed)
        {
            disposed = true;
            monitorTimer.Dispose();
            hooks?.Dispose();
            monitor?.CancelClick();
            while (pendingSelections.TryDequeue(out Selection? selection))
                selection.Dispose();
            settingsWindow?.Dispose();
            tray.Dispose();
            menu.Dispose();
            idleIcon.Dispose();
            foreach (Icon icon in teamIcons)
                icon.Dispose();
            banner.Dispose();
            dispatcher.Dispose();
        }
        base.Dispose(disposing);
    }
}
