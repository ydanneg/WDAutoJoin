namespace WardogsSlotSpot;

internal sealed record DelayRange(int MinimumMs, int MaximumMs)
{
    internal const int LimitMs = 10000;

    internal bool IsValid(int minimum = 0) =>
        MinimumMs >= minimum && MaximumMs >= MinimumMs && MaximumMs <= LimitMs;

    internal int Sample(Random? random = null) => MinimumMs == MaximumMs
        ? MinimumMs
        : (random ?? Random.Shared).Next(MinimumMs, MaximumMs + 1);
}

internal sealed record ClickTimingSettings
{
    internal static ClickTimingSettings Defaults { get; } = new();

    internal DelayRange Reaction { get; init; } = new(BuildConfig.ReactionDelayMs, BuildConfig.ReactionDelayMaxMs);
    internal DelayRange Hold { get; init; } = new(BuildConfig.ButtonHoldMs, BuildConfig.ButtonHoldMaxMs);
    internal DelayRange Release { get; init; } = new(BuildConfig.ReleaseSettleMs, BuildConfig.ReleaseSettleMaxMs);
    internal DelayRange Retry { get; init; } = new(BuildConfig.RetryDelayMs, BuildConfig.RetryDelayMaxMs);

    internal bool IsValid => Reaction.IsValid() && Hold.IsValid(1) && Release.IsValid() && Retry.IsValid(1);
}
