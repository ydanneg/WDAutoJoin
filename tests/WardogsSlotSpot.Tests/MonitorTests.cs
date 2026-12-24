using System.Drawing.Imaging;

namespace WardogsSlotSpot.Tests;

public sealed class MonitorTests
{
    // Keep exact-deadline regressions independent of the randomized product defaults.
    private static readonly ClickTimingSettings FixedTiming = new()
    {
        Reaction = new(0, 0), Hold = new(30, 30), Release = new(30, 30), Retry = new(125, 125),
    };

    [Theory]
    [InlineData(0, "b0r1g0", "b1r0g0", false)]
    [InlineData(1, "b1r0g0", "b0r1g0", false)]
    [InlineData(2, "b1r0g0", "b1r0g1", false)]
    [InlineData(0, "b0r1g0", "b1r0g0", true)]
    [InlineData(1, "b1r0g0", "b0r1g0", true)]
    [InlineData(2, "b1r0g0", "b1r0g1", true)]
    public void FirstAvailableFrameClicksTheSelectedPointAndRetries(int team, string dim, string bright, bool filtered)
    {
        using Bitmap dimOriginal = Captures.Load(dim);
        using Bitmap brightOriginal = Captures.Load(bright);
        using Bitmap inactive = filtered ? Captures.Filter(dimOriginal, gain: 2, offset: -25) : new Bitmap(dimOriginal);
        using Bitmap available = filtered ? Captures.Filter(brightOriginal, gain: 2, offset: -25) : new Bitmap(brightOriginal);
        var session = new Session(inactive, team);
        Point target = session.Target;
        Assert.Equal(MonitorState.Show, session.Monitor.Tick());
        Assert.Empty(session.Buttons);
        session.Screen.Image = available;
        session.Screen.GestureHeld = true;
        Assert.Equal(MonitorState.Show, session.Monitor.Tick());
        Assert.Empty(session.Buttons);
        session.Screen.GestureHeld = false;

        Assert.Equal(MonitorState.Hidden, session.Monitor.Tick());
        Assert.Equal((true, target, session.Now), Assert.Single(session.Buttons));
        Assert.Equal(1, session.Hides);
        Assert.Equal(0, session.Monitor.Attempts);
        Assert.Equal(MonitorState.Hidden, session.Step(.029));
        Assert.Single(session.Buttons);
        Assert.Equal(MonitorState.Hidden, session.Step(.002));
        Assert.Equal((false, target, session.Now), session.Buttons[1]);
        Assert.Equal(1, session.Monitor.Attempts);
        Assert.Equal(MonitorState.Show, session.Step(.031));
        Assert.Equal(session.OriginalCursor, session.Cursor);
        Assert.Equal(MonitorState.Show, session.Step(.093));
        Assert.Equal(2, session.Buttons.Count);
        Assert.Equal(MonitorState.Hidden, session.Step(.002));
        Assert.Equal((true, target, session.Now), session.Buttons[2]);
        Assert.Equal(MonitorState.Hidden, session.Step(.031));
        Assert.Equal(2, session.Monitor.Attempts);
        Assert.Equal(MonitorState.Show, session.Step(.031));

        session.Screen.Foreground = false;
        session.Screen.Bounds = new Rectangle(new Point(-640, 80), available.Size);
        Assert.Equal(MonitorState.Paused, session.Step(.5));
        Assert.Equal(4, session.Buttons.Count);
        session.Screen.Foreground = true;
        Assert.Equal(MonitorState.Hidden, session.Step(.01));
        Assert.Equal((true, session.Target, session.Now), session.Buttons[4]);
        session.Screen.Foreground = false;
        Assert.Equal(MonitorState.Paused, session.Step(.01));
        Assert.Equal((false, session.Target, session.Now), session.Buttons[5]);
        Assert.Equal(session.OriginalCursor, session.Cursor);
        Assert.Equal(2, session.Monitor.Attempts);
    }

    [Fact]
    public void BrightSelectionIsRecheckedAndNewOpeningBypassesCooldown()
    {
        using Bitmap bright = Captures.Load("b1r0g1");
        using Bitmap dim = Captures.Load("b1r0g0");
        var session = new Session(bright, 2);
        Assert.True(session.Monitor.Watch.Ready);
        session.Screen.Image = dim;
        Assert.Equal(MonitorState.Show, session.Monitor.Tick());
        Assert.Empty(session.Buttons);
        Assert.False(session.Monitor.Watch.Ready);

        session.Screen.Image = bright;
        Assert.Equal(MonitorState.Hidden, session.Step(.01));
        Assert.Equal(MonitorState.Hidden, session.Step(.031));
        session.Screen.Image = dim;
        Assert.Equal(MonitorState.Show, session.Step(.031));
        Assert.Equal(MonitorState.Show, session.Step(.01));
        session.Screen.Image = bright;
        Assert.Equal(MonitorState.Hidden, session.Step(.01));
        Assert.Equal(3, session.Buttons.Count);
    }

    [Fact]
    public void MissingTimeoutIsContinuousAndResetsAfterReturnOrFocusLoss()
    {
        using Bitmap available = Captures.Load("b1r0g1");
        using var blank = new Bitmap(available.Width, available.Height, PixelFormat.Format24bppRgb);
        var session = new Session(available, 2);
        session.Screen.Image = blank;
        Assert.Equal(MonitorState.Show, session.Monitor.Tick());
        Assert.Equal(MonitorState.Show, session.Step(9.9));
        Assert.NotNull(session.Monitor.Watch.MissingSince);
        session.Screen.Foreground = false;
        Assert.Equal(MonitorState.Paused, session.Step(60));
        Assert.Null(session.Monitor.Watch.MissingSince);
        session.Screen.Foreground = true;
        Assert.Equal(MonitorState.Show, session.Monitor.Tick());
        Assert.Equal(MonitorState.Show, session.Step(9.99));

        session.Screen.Image = available;
        Assert.Equal(MonitorState.Hidden, session.Monitor.Tick());
        Assert.Null(session.Monitor.Watch.MissingSince);
        session.Screen.Image = blank;
        Assert.Equal(MonitorState.Hidden, session.Step(.031));
        Assert.Equal(MonitorState.Show, session.Step(.031));
        Assert.Equal(MonitorState.Show, session.Monitor.Tick());
        Assert.Equal(MonitorState.Show, session.Step(9.99));
        Assert.Equal(MonitorState.Missing, session.Step(.02));
        Assert.Equal(0, session.Monitor.Watch.Remaining);
        Assert.Equal(2, session.Buttons.Count);
    }

    [Fact]
    public void WindowChangesAndDraggingPreventStaleClicks()
    {
        using Bitmap available = Captures.Load("b1r0g1");
        var session = new Session(available, 2);
        Assert.Equal(MonitorState.Dragging, session.Monitor.Tick(dragging: true));
        Assert.Empty(session.Buttons);
        session.Screen.OnCapture = () => session.Screen.Bounds = new Rectangle(new Point(200, 300), available.Size);
        Assert.Equal(MonitorState.MovedDuringCapture, session.Monitor.Tick());
        Assert.Empty(session.Buttons);
        session.Screen.OnCapture = null;
        Assert.Equal(MonitorState.Hidden, session.Monitor.Tick());
        session.Screen.Bounds = new Rectangle(new Point(400, 500), available.Size);
        Assert.Equal(MonitorState.MovedDuringClick, session.Monitor.Tick());
        session.Monitor.CancelClick();
        Assert.Equal(2, session.Buttons.Count);
        Assert.Equal(session.OriginalCursor, session.Cursor);

        session.Screen.Bounds = new Rectangle(Point.Empty, new Size(available.Width + 1, available.Height));
        Assert.Equal(MonitorState.Resized, session.Monitor.Tick());
        session.Screen.WindowExists = false;
        Assert.Equal(MonitorState.Closed, session.Monitor.Tick());
    }

    [Fact]
    public void DelayedClickRechecksAvailabilityAndRestartsAfterAnOpeningCloses()
    {
        using Bitmap bright = Captures.Load("b1r0g1");
        using Bitmap dim = Captures.Load("b1r0g0");
        var session = new Session(bright, 2, FixedTiming with { Reaction = new(100, 100) });
        Assert.Equal(MonitorState.Show, session.Monitor.Tick());
        Assert.True(session.Monitor.WaitingToClick);
        Assert.Equal(session.OriginalCursor, session.Cursor);
        Assert.Empty(session.Buttons);
        session.Screen.Image = dim;
        Assert.Equal(MonitorState.Show, session.Step(.101));
        Assert.False(session.Monitor.WaitingToClick);
        Assert.Empty(session.Buttons);
        session.Screen.Image = bright;
        Assert.Equal(MonitorState.Show, session.Monitor.Tick());
        Assert.Equal(MonitorState.Show, session.Step(.099));
        Assert.Empty(session.Buttons);
        Assert.Equal(MonitorState.Hidden, session.Step(.002));
        Assert.Equal((true, session.Target, session.Now), Assert.Single(session.Buttons));
    }

    [Fact]
    public void RandomReactionExpiresWithinItsRangeAndResetsAfterFocusLossOrGesture()
    {
        using Bitmap bright = Captures.Load("b1r0g1");
        var session = new Session(bright, 2, FixedTiming with { Reaction = new(100, 150) });
        Assert.Equal(MonitorState.Show, session.Monitor.Tick());
        Assert.Equal(MonitorState.Show, session.Step(.099));
        session.Screen.Foreground = false;
        Assert.Equal(MonitorState.Paused, session.Step(1));
        Assert.False(session.Monitor.WaitingToClick);
        session.Screen.Foreground = true;
        Assert.Equal(MonitorState.Show, session.Monitor.Tick());
        session.Screen.GestureHeld = true;
        Assert.Equal(MonitorState.Show, session.Step(1));
        Assert.False(session.Monitor.WaitingToClick);
        session.Screen.GestureHeld = false;
        Assert.Equal(MonitorState.Show, session.Monitor.Tick());
        Assert.Equal(MonitorState.Show, session.Step(.099));
        Assert.Empty(session.Buttons);
        Assert.Equal(MonitorState.Hidden, session.Step(.052));
        Assert.Single(session.Buttons);
    }

    [Fact]
    public void CustomHoldCursorReturnAndRetryDelaysAreUsedAndHeldPressCanBeCancelled()
    {
        using Bitmap bright = Captures.Load("b1r0g1");
        var timing = FixedTiming with { Hold = new(80, 80), Release = new(60, 60), Retry = new(300, 300) };
        var session = new Session(bright, 2, timing);
        Assert.Equal(MonitorState.Hidden, session.Monitor.Tick());
        Assert.Equal(MonitorState.Hidden, session.Step(.079));
        Assert.Single(session.Buttons);
        Assert.Equal(MonitorState.Hidden, session.Step(.002));
        Assert.Equal(2, session.Buttons.Count);
        Assert.Equal(1, session.Monitor.Attempts);
        Assert.Equal(MonitorState.Hidden, session.Step(.059));
        Assert.Equal(session.Target, session.Cursor);
        Assert.Equal(MonitorState.Show, session.Step(.002));
        Assert.Equal(session.OriginalCursor, session.Cursor);
        Assert.Equal(MonitorState.Show, session.Step(.238));
        Assert.Equal(2, session.Buttons.Count);
        Assert.Equal(MonitorState.Hidden, session.Step(.002));
        Assert.Equal(3, session.Buttons.Count);
        session.Screen.Foreground = false;
        Assert.Equal(MonitorState.Paused, session.Monitor.Tick());
        Assert.False(session.Buttons[3].Down);
        Assert.Equal(session.OriginalCursor, session.Cursor);
        Assert.Equal(1, session.Monitor.Attempts);
    }

    [Fact]
    public void MissingCardsAndDraggingDiscardPendingReactionDelay()
    {
        using Bitmap bright = Captures.Load("b1r0g1");
        using var blank = new Bitmap(bright.Width, bright.Height, PixelFormat.Format24bppRgb);
        var session = new Session(bright, 2, FixedTiming with { Reaction = new(100, 100) });
        Assert.Equal(MonitorState.Show, session.Monitor.Tick());
        session.Screen.Image = blank;
        Assert.Equal(MonitorState.Show, session.Step(.101));
        Assert.False(session.Monitor.WaitingToClick);
        session.Screen.Image = bright;
        Assert.Equal(MonitorState.Show, session.Monitor.Tick());
        Assert.Equal(MonitorState.Dragging, session.Monitor.Tick(dragging: true));
        Assert.False(session.Monitor.WaitingToClick);
        Assert.Equal(MonitorState.Show, session.Step(1));
        Assert.Empty(session.Buttons);
        Assert.Equal(MonitorState.Hidden, session.Step(.101));
    }

    [Fact]
    public void StopDiscardsPendingClickWithoutPressingOrMovingTheCursor()
    {
        using Bitmap bright = Captures.Load("b1r0g1");
        var session = new Session(bright, 2, FixedTiming with { Reaction = new(100, 100) });
        Assert.Equal(MonitorState.Show, session.Monitor.Tick());
        Assert.True(session.Monitor.WaitingToClick);
        session.Monitor.CancelClick();
        session.Monitor.CancelClick();
        Assert.False(session.Monitor.WaitingToClick);
        Assert.Empty(session.Buttons);
        Assert.Equal(session.OriginalCursor, session.Cursor);
        Assert.Equal(0, session.Monitor.Attempts);
    }

    [Fact]
    public void RandomRetryNeverStartsBeforeItsMinimumAndCompletesByItsMaximum()
    {
        using Bitmap bright = Captures.Load("b1r0g1");
        var timing = FixedTiming with { Hold = new(1, 1), Release = new(0, 0), Retry = new(100, 200) };
        var session = new Session(bright, 2, timing);
        Assert.Equal(MonitorState.Hidden, session.Monitor.Tick());
        for (int attempt = 0; attempt < 5; attempt++)
        {
            Assert.Equal(MonitorState.Hidden, session.Step(.002));
            Assert.Equal(attempt + 1, session.Monitor.Attempts);
            Assert.Equal(MonitorState.Show, session.Step(.001));
            Assert.Equal(MonitorState.Show, session.Step(.098));
            Assert.Equal(2 * (attempt + 1), session.Buttons.Count);
            Assert.Equal(MonitorState.Hidden, session.Step(.102));
        }
        session.Monitor.CancelClick();
    }

    private sealed class Session
    {
        internal FakeScreen Screen { get; }
        internal GameMonitor Monitor { get; }
        internal Point OriginalCursor { get; } = new(100, 100);
        internal Point Cursor { get; private set; }
        internal double Now { get; private set; } = 100;
        internal int Hides { get; private set; }
        internal List<(bool Down, Point Cursor, double Time)> Buttons { get; } = [];
        internal Point Target => new(Screen.Bounds.Left + Monitor.Watch.ClickPosition.X,
            Screen.Bounds.Top + Monitor.Watch.ClickPosition.Y);

        internal Session(Bitmap image, int team, ClickTimingSettings? timing = null)
        {
            timing ??= FixedTiming;
            Point point = Captures.Centers[team];
            CardLayout layout = CardDetection.Detect(image, point);
            var watch = new CardWatch(42, team, layout, image, point, timing);
            Screen = new FakeScreen(image);
            Cursor = OriginalCursor;
            var click = new JoinClick(() => Cursor, point => Cursor = point,
                down => Buttons.Add((down, Cursor, Now)), () => Now, timing: timing);
            Monitor = new GameMonitor(watch, Screen, click, () => Now, () => Hides++, timing);
        }

        internal MonitorState Step(double seconds)
        {
            Now += seconds;
            return Monitor.Tick();
        }
    }

    private sealed class FakeScreen(Bitmap image) : IGameScreen
    {
        public Rectangle Bounds { get; set; } = new(new Point(150, 90), image.Size);
        public Bitmap Image { get; set; } = image;
        public bool Foreground { get; set; } = true;
        public bool WindowExists { get; set; } = true;
        public bool GestureHeld { get; set; }
        public Action? OnCapture { get; set; }

        public bool Exists(nint window) => window == 42 && WindowExists;
        public bool Active(nint window) => window == 42 && Foreground;
        public Rectangle ClientBounds(nint window) => Bounds;
        public bool SelectionGestureHeld() => GestureHeld;

        public Bitmap Capture(Rectangle bounds)
        {
            bounds.Offset(-Bounds.X, -Bounds.Y);
            Bitmap captured = Image.Clone(bounds, PixelFormat.Format24bppRgb);
            OnCapture?.Invoke();
            return captured;
        }
    }
}
