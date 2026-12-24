namespace WardogsSlotSpot;

internal static class BuildConfig
{
    internal const int PollIntervalMs = 10;
    internal const int MoveSettleMs = 0;
    internal const int ReactionDelayMs = 0;
    internal const int ReactionDelayMaxMs = 180;
    internal const int ButtonHoldMs = 30;
    internal const int ButtonHoldMaxMs = 90;
    internal const int ReleaseSettleMs = 30;
    internal const int ReleaseSettleMaxMs = 120;
    internal const int RetryDelayMs = 125;
    internal const int RetryDelayMaxMs = 500;
    internal const int DisappearTimeoutSeconds = 10;
    internal const int AvailableFrames = 1;

    // Blue, red, green, in the order they appear on screen.
    internal static readonly int[] AvailableLevels = [80, 95, 90];
    internal static readonly Color[] TeamColors =
        [Color.FromArgb(74, 173, 226), Color.FromArgb(242, 74, 55), Color.FromArgb(27, 210, 76)];
    internal static readonly Size BannerSize = new(320, 30);
    internal static readonly string[] StopKeys =
        ["Ctrl+Alt+F10", "Ctrl+Alt+F11", "Ctrl+Alt+F12", "Ctrl+Shift+F11", "Ctrl+Shift+F12"];
    internal static readonly string[] SelectionKeys = ["Ctrl+Alt", "Ctrl+Shift", "Alt+Shift"];
}
