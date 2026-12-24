namespace WardogsSlotSpot;

internal enum ClickPhase { Idle, Moving, Pressed, Released }

internal sealed class JoinClick(Func<Point> getPosition, Action<Point> move, Action<bool> button,
    Func<double> clock, int moveSettleMs = BuildConfig.MoveSettleMs, ClickTimingSettings? timing = null)
{
    private readonly ClickTimingSettings timings = timing ?? ClickTimingSettings.Defaults;
    private Point previous;
    private double deadline;

    internal ClickPhase Phase { get; private set; }
    internal bool Active => Phase != ClickPhase.Idle;

    internal void Start(Point target)
    {
        if (Active)
            throw new InvalidOperationException(Texts.Get("click_in_progress"));
        previous = getPosition();
        Phase = ClickPhase.Moving;
        move(target);
        deadline = clock() + moveSettleMs / 1000.0;
        Advance();
    }

    // Report an attempt exactly when the button was successfully released.
    internal bool Advance()
    {
        double now = clock();
        if (!Active || now < deadline)
            return false;

        switch (Phase)
        {
            case ClickPhase.Moving:
                button(true);
                Phase = ClickPhase.Pressed;
                deadline = now + timings.Hold.Sample() / 1000.0;
                break;
            case ClickPhase.Pressed:
                button(false);
                Phase = ClickPhase.Released;
                deadline = now + timings.Release.Sample() / 1000.0;
                return true;
            case ClickPhase.Released:
                Cancel();
                break;
        }
        return false;
    }

    internal void Cancel()
    {
        if (!Active)
            return;
        ClickPhase phase = Phase;
        Phase = ClickPhase.Idle;
        try
        {
            if (phase == ClickPhase.Pressed)
                button(false);
        }
        finally
        {
            move(previous);
        }
    }
}
