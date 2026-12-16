namespace WardogsSlotSpot;

internal sealed class TrayIcons : IDisposable
{
    internal Icon App { get; } = Load("App", SystemInformation.IconSize);
    internal Icon Idle { get; } = Load("Idle", SystemInformation.SmallIconSize);

    // Match CardWatch's blue, red, green team order.
    private readonly Icon[] active = new[] { "Blue", "Red", "Green" }.Select(LoadTrayIcon).ToArray();
    private readonly Icon[] paused = new[] { "BluePaused", "RedPaused", "GreenPaused" }.Select(LoadTrayIcon).ToArray();

    internal Icon ForTeam(int team, bool isPaused = false) => isPaused ? paused[team] : active[team];

    private static Icon LoadTrayIcon(string name) => Load(name, SystemInformation.SmallIconSize);

    private static Icon Load(string name, Size size)
    {
        using Stream stream = typeof(TrayIcons).Assembly.GetManifestResourceStream($"WardogsSlotSpot.Icons.{name}.ico")
            ?? throw new InvalidOperationException($"Missing icon: {name}");
        return new Icon(stream, size);
    }

    public void Dispose()
    {
        App.Dispose();
        Idle.Dispose();
        foreach (Icon icon in active)
            icon.Dispose();
        foreach (Icon icon in paused)
            icon.Dispose();
    }
}
