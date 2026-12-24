using System.ComponentModel;

namespace WardogsSlotSpot;

internal interface IGameScreen
{
    bool Exists(nint window);
    bool Active(nint window);
    Rectangle ClientBounds(nint window);
    Bitmap Capture(Rectangle bounds);
    bool SelectionGestureHeld();
}

internal sealed class WindowsGameScreen : IGameScreen
{
    public bool Exists(nint window) => Native.IsWindow(window);

    public bool Active(nint window) => Native.GetForegroundWindow() == window
        && !Native.IsIconic(window) && !Native.Down(Keys.LWin) && !Native.Down(Keys.RWin);

    public Rectangle ClientBounds(nint window) => Native.ClientBounds(window);

    public Bitmap Capture(Rectangle bounds) => Native.Capture(bounds);

    public bool SelectionGestureHeld() => Native.Modifiers() != Keys.None || Native.Down(Keys.LButton);
}

internal enum MonitorState { Show, Hidden, Paused, Dragging, Closed, Resized, MovedDuringClick, MovedDuringCapture, Missing }

internal sealed class GameMonitor(CardWatch watch, IGameScreen screen, JoinClick click, Func<double> clock,
    Action hideBanner, ClickTimingSettings? timing = null)
{
    private readonly ClickTimingSettings timings = timing ?? ClickTimingSettings.Defaults;
    private double? clickAt;
    private Rectangle clickBounds;
    internal CardWatch Watch { get; } = watch;
    internal int Attempts { get; private set; }
    internal bool WaitingToClick => clickAt.HasValue;

    internal MonitorState Tick(bool dragging = false)
    {
        nint window = Watch.Window;
        if (!screen.Exists(window))
            return MonitorState.Closed;
        if (!screen.Active(window))
            return Pause();

        Rectangle bounds = screen.ClientBounds(window);
        if (bounds.Size != Watch.WindowSize)
            return MonitorState.Resized;
        if (dragging)
        {
            clickAt = null;
            return MonitorState.Dragging;
        }

        if (click.Active)
        {
            if (bounds != clickBounds)
                return MonitorState.MovedDuringClick;
            if (click.Phase == ClickPhase.Moving && screen.SelectionGestureHeld())
            {
                CancelClick();
                Watch.Pause();
                return MonitorState.Show;
            }
            if (click.Advance())
            {
                Attempts++;
                Watch.Clicked(clock());
            }
            return click.Active ? MonitorState.Hidden : MonitorState.Show;
        }

        Rectangle capture = Watch.CaptureBox;
        capture.Offset(bounds.Location);
        WatchAction action;
        try
        {
            using Bitmap image = screen.Capture(capture);
            if (!screen.Active(window))
                return Pause();
            action = Watch.Observe(image, clock());
        }
        catch (Win32Exception) when (!screen.Active(window))
        {
            return Pause();
        }

        if (action == WatchAction.Stop)
        {
            clickAt = null;
            return MonitorState.Missing;
        }
        if (action != WatchAction.Click || screen.SelectionGestureHeld())
        {
            clickAt = null;
            return MonitorState.Show;
        }

        // Keep capturing during the reaction delay: an opening may close before it expires.
        double now = clock();
        clickAt ??= now + timings.Reaction.Sample() / 1000.0;
        if (now < clickAt.Value)
            return MonitorState.Show;
        if (screen.ClientBounds(window) != bounds)
            return MonitorState.MovedDuringCapture;
        if (!screen.Active(window))
            return Pause();

        // The banner can cover the selected point if the user dragged it there.
        hideBanner();
        clickAt = null;
        clickBounds = bounds;
        Point target = Watch.ClickPosition;
        target.Offset(bounds.Location);
        click.Start(target);
        return MonitorState.Hidden;
    }

    private MonitorState Pause()
    {
        CancelClick();
        if (!Watch.Paused)
            Watch.Pause();
        return MonitorState.Paused;
    }

    internal void CancelClick()
    {
        clickAt = null;
        try
        {
            click.Cancel();
        }
        catch (Exception error)
        {
            Program.Log(error);
        }
    }
}
