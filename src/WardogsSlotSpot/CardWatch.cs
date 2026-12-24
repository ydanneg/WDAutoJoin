namespace WardogsSlotSpot;

internal enum WatchAction { Wait, Click, Stop }

internal sealed class CardWatch
{
    private readonly Rectangle[] emblems;
    private readonly int[] initialCounts;
    private bool initialAvailable;
    private int matches;
    private double retryAt;
    private readonly ClickTimingSettings timings;

    internal nint Window { get; }
    internal int Team { get; }
    internal Size WindowSize { get; }
    internal Point ClickPosition { get; }
    internal Rectangle CaptureBox { get; }
    internal double? MissingSince { get; private set; }
    internal double Remaining { get; private set; } = BuildConfig.DisappearTimeoutSeconds;
    internal bool Paused { get; private set; }
    internal bool Ready => initialAvailable || matches >= BuildConfig.AvailableFrames;

    internal CardWatch(nint window, int team, CardLayout layout, Bitmap image, Point clickPosition,
        ClickTimingSettings? timing = null)
    {
        timings = timing ?? ClickTimingSettings.Defaults;
        Window = window;
        Team = team;
        WindowSize = image.Size;
        ClickPosition = clickPosition;
        CaptureBox = Rectangle.Union(layout.Cards[0], layout.Cards[2]);
        emblems = layout.Emblems.Select(box =>
        {
            box.Offset(-CaptureBox.X, -CaptureBox.Y);
            return box;
        }).ToArray();
        var signals = layout.Emblems.Select((box, i) => CardDetection.EmblemSignal(image, box, i)).ToArray();
        initialCounts = signals.Select(signal => signal.Count).ToArray();
        initialAvailable = signals[team].Level >= BuildConfig.AvailableLevels[team];
    }

    internal void Pause()
    {
        Paused = true;
        ClearAvailability();
        ResetMissing();
    }

    internal void Clicked(double now)
    {
        ClearAvailability();
        retryAt = now + timings.Retry.Sample() / 1000.0;
    }

    internal WatchAction Observe(Bitmap image, double now)
    {
        Paused = false;
        double selectedLevel = 0;
        for (int team = 0; team < emblems.Length; team++)
        {
            var (level, count) = CardDetection.EmblemSignal(image, emblems[team], team);
            int expected = initialCounts[team];
            if (count < Math.Max(8, expected * .4) || count > expected * 2.2)
            {
                ClearAvailability();
                MissingSince ??= now;
                Remaining = Math.Max(0, BuildConfig.DisappearTimeoutSeconds - (now - MissingSince.Value));
                return Remaining <= 0 ? WatchAction.Stop : WatchAction.Wait;
            }
            if (team == Team)
                selectedLevel = level;
        }

        ResetMissing();
        bool available = selectedLevel >= BuildConfig.AvailableLevels[Team];
        // New openings do not inherit the cooldown from the previous opening.
        if (!available)
            ClearAvailability();
        matches = available && now >= retryAt ? matches + 1 : 0;
        return Ready ? WatchAction.Click : WatchAction.Wait;
    }

    private void ClearAvailability()
    {
        initialAvailable = false;
        matches = 0;
        retryAt = 0;
    }

    private void ResetMissing()
    {
        MissingSince = null;
        Remaining = BuildConfig.DisappearTimeoutSeconds;
    }
}
