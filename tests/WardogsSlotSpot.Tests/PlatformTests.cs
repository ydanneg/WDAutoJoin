using System.Buffers.Binary;
using System.Runtime.InteropServices;

namespace WardogsSlotSpot.Tests;

public sealed class PlatformTests
{
    [Fact]
    public void EmbeddedTrayIconsLoadForAllTeamStates()
    {
        using var icons = new TrayIcons();
        Assert.Equal(SystemInformation.IconSize, icons.App.Size);
        Assert.Equal(SystemInformation.SmallIconSize, icons.Idle.Size);
        for (int team = 0; team < BuildConfig.TeamColors.Length; team++)
        {
            Assert.Equal(SystemInformation.SmallIconSize, icons.ForTeam(team).Size);
            Assert.Equal(SystemInformation.SmallIconSize, icons.ForTeam(team, isPaused: true).Size);
        }
    }

    [Fact]
    public void DelayedPressAndHeldButtonCanBothBeCancelled()
    {
        double now = 100;
        var cursor = new Point(5, 6);
        Point original = cursor;
        var target = new Point(20, 30);
        var events = new List<bool>();
        var click = new JoinClick(() => cursor, value => cursor = value, events.Add, () => now, moveSettleMs: 15);
        click.Start(target);
        Assert.Equal(ClickPhase.Moving, click.Phase);
        Assert.Equal(target, cursor);
        click.Cancel();
        Assert.Empty(events);
        Assert.Equal(original, cursor);

        click.Start(target);
        now += .016;
        Assert.False(click.Advance());
        Assert.Equal(ClickPhase.Pressed, click.Phase);
        click.Cancel();
        click.Cancel();
        Assert.Equal(new[] { true, false }, events);
        Assert.Equal(original, cursor);
        Assert.False(click.Active);
    }

    [Fact]
    public void RejectedPressDoesNotCountAndRestoresCursor()
    {
        double now = 100;
        var cursor = new Point(5, 6);
        Point original = cursor;
        var click = new JoinClick(() => cursor, point => cursor = point,
            _ => throw new InvalidOperationException("Rejected"), () => now);
        Assert.Throws<InvalidOperationException>(() => click.Start(new Point(10, 12)));
        click.Cancel();
        Assert.False(click.Advance());
        Assert.Equal(original, cursor);
    }

    [Fact]
    public void SendInputUsesTheNativeMouseLayoutAndFlags()
    {
        Assert.Equal(IntPtr.Size == 8 ? 40 : 28, Marshal.SizeOf<Native.Input>());
        Assert.Equal(IntPtr.Size == 8 ? 8 : 4, Marshal.OffsetOf<Native.Input>("Mouse").ToInt32());
        Assert.Equal(0u, Native.ButtonInput(true).Type);
        Assert.Equal(2u, Native.ButtonInput(true).Mouse.Flags);
        Assert.Equal(4u, Native.ButtonInput(false).Mouse.Flags);
    }

    [Theory]
    [InlineData("WDAutoJoin")]
    [InlineData("WardogsClicker")]
    public void CopiesAndRoundTripsLegacySettings(string previousApp)
    {
        string appData = Path.Combine(Path.GetTempPath(), $"WardogsSlotSpot.Tests-{Guid.NewGuid():N}");
        try
        {
            string legacy = Path.Combine(appData, previousApp);
            Directory.CreateDirectory(legacy);
            const string json = """{"activation":"Ctrl+Alt+F11","learning":"Alt+Shift","overlay_offset":[-123,456]}""";
            string oldPath = Path.Combine(legacy, "settings.json");
            File.WriteAllText(oldPath, json);
            string path = AppSettings.ResolvePath(appData);
            Assert.Equal(Path.Combine(appData, "WardogsSlotSpot", "settings.json"), path);
            Assert.Equal(json, File.ReadAllText(path));
            var expected = new AppSettings("Ctrl+Alt+F11", "Alt+Shift", new Point(-123, 456));
            Assert.Equal(expected, AppSettings.Load(path));

            AppSettings updated = expected with { StopShortcut = "Ctrl+Shift+F12" };
            updated.Save(path);
            Assert.Equal(updated, AppSettings.Load(AppSettings.ResolvePath(appData)));
            Assert.Equal(json, File.ReadAllText(oldPath));
            Assert.Contains("\"stop_shortcut\"", File.ReadAllText(path));
            Assert.Contains("\"overlay_offset\":[-123,456]", File.ReadAllText(path));
        }
        finally
        {
            Directory.Delete(appData, recursive: true);
        }
    }

    [Fact]
    public void PrefersWDAutoJoinSettingsOverOlderWardogsClickerSettings()
    {
        string appData = Path.Combine(Path.GetTempPath(), $"WardogsSlotSpot.Tests-{Guid.NewGuid():N}");
        try
        {
            string previous = Path.Combine(appData, "WDAutoJoin");
            string legacy = Path.Combine(appData, "WardogsClicker");
            Directory.CreateDirectory(previous);
            Directory.CreateDirectory(legacy);
            File.WriteAllText(Path.Combine(legacy, "settings.json"), """{"activation":"Ctrl+Alt+F11"}""");
            File.WriteAllText(Path.Combine(previous, "settings.json"), """{"stop_shortcut":"Ctrl+Shift+F12"}""");
            Assert.Equal("Ctrl+Shift+F12", AppSettings.Load(AppSettings.ResolvePath(appData)).StopShortcut);
        }
        finally
        {
            Directory.Delete(appData, recursive: true);
        }
    }

    [Fact]
    public void DefaultsApplyToInvalidOrMissingSettingsWithoutOverwritingExistingChoices()
    {
        string appData = Path.Combine(Path.GetTempPath(), $"WardogsSlotSpot.Tests-{Guid.NewGuid():N}");
        try
        {
            string path = AppSettings.ResolvePath(appData);
            Assert.Equal(AppSettings.Defaults, AppSettings.Load(path));
            File.WriteAllText(path, """{"stop_shortcut":"Ctrl+Alt+F12","selection_modifier":"Unknown","overlay_offset":[true,0]}""");
            Assert.Equal(AppSettings.Defaults with { StopShortcut = "Ctrl+Alt+F12" }, AppSettings.Load(path));
        }
        finally
        {
            Directory.Delete(appData, recursive: true);
        }
    }

    [Fact]
    public void MatchesWindowsStartupApprovalAndInstallerArguments()
    {
        Assert.True(Startup.IsEnabled("app.exe", null));
        Assert.False(Startup.IsEnabled(null, Startup.ApprovalData(true, 100)));
        byte[] enabled = Startup.ApprovalData(true, 100);
        byte[] disabled = Startup.ApprovalData(false, 100);
        Assert.True(Startup.IsEnabled("app.exe", enabled));
        Assert.False(Startup.IsEnabled("app.exe", disabled));
        Assert.Equal(0, BinaryPrimitives.ReadInt64LittleEndian(enabled.AsSpan(4)));
        Assert.Equal(100, BinaryPrimitives.ReadInt64LittleEndian(disabled.AsSpan(4)));
        enabled[0] = 6;
        disabled[0] = 7;
        Assert.True(Startup.IsEnabled("app.exe", enabled));
        Assert.False(Startup.IsEnabled("app.exe", disabled));
#if STORE
        Assert.Null(Startup.InstallerChoice(["--installer-startup=1"]));
        Assert.Null(Startup.InstallerChoice(["--installer-startup="]));
        Assert.Throws<InvalidOperationException>(() => Startup.SetEnabled(true));
#else
        Assert.True(Startup.InstallerChoice(["--installer-startup=1"]));
        Assert.False(Startup.InstallerChoice(["--installer-startup="]));
#endif
        Assert.Null(Startup.InstallerChoice([]));
    }

#if STORE
    [Theory]
    [InlineData(Windows.ApplicationModel.StartupTaskState.Disabled, false, true)]
    [InlineData(Windows.ApplicationModel.StartupTaskState.Enabled, true, true)]
    [InlineData(Windows.ApplicationModel.StartupTaskState.DisabledByUser, false, false)]
    [InlineData(Windows.ApplicationModel.StartupTaskState.DisabledByPolicy, false, false)]
    [InlineData(Windows.ApplicationModel.StartupTaskState.EnabledByPolicy, true, false)]
    public void PackagedStartupRespectsUserAndPolicyChoices(
        Windows.ApplicationModel.StartupTaskState state, bool enabled, bool canChange)
    {
        Assert.Equal(new Startup.Status(enabled, canChange), Startup.PackagedStatus(state));
    }
#endif

    [Fact]
    public void WaitingBannerKeepsItsNativeTopmostStyleWhenShownAgain()
    {
        const int extendedStyle = -20;
        const int topmost = 0x00000008;
        const int noActivate = 0x08000000;
        using var banner = new Banner();
        banner.SetStatus(Color.Green, "Green · waiting (0)");
        banner.Place(new Point(20, 30));
        Assert.Equal(topmost | noActivate, GetWindowLong(banner.Handle, extendedStyle) & (topmost | noActivate));

        banner.Hide();
        banner.Place(new Point(20, 30));
        Assert.Equal(topmost | noActivate, GetWindowLong(banner.Handle, extendedStyle) & (topmost | noActivate));
    }

    [DllImport("user32.dll", EntryPoint = "GetWindowLongW")]
    private static extern int GetWindowLong(nint window, int index);

    [Fact]
    public void BannerFollowsClientBoundsAndClampsToTheTargetMonitor()
    {
        var cards = Rectangle.FromLTRB(60, 100, 660, 340);
        Assert.Equal(new Point(300, 448), Banner.Position(new Rectangle(100, 100, 800, 600), cards, null));
        Assert.Equal(new Point(-680, 150), Banner.Position(new Rectangle(120, 130, 800, 600), cards, new Point(-800, 20)));
        var work = Rectangle.FromLTRB(-1280, 0, 0, 680);
        Assert.Equal(new Point(-680, 150), Banner.KeepVisible(new Point(-680, 150), work));
        Assert.Equal(new Point(-1280, 650), Banner.KeepVisible(new Point(-2000, 800), work));
    }

    [Theory]
    [InlineData(1900, 1060, 0, 1040, 1920, 40, 1900, 1040, true, true)]
    [InlineData(1900, 10, 0, 0, 1920, 40, 1900, 40, true, false)]
    [InlineData(10, 1060, 0, 0, 40, 1080, 40, 1060, false, true)]
    [InlineData(1900, 1060, 1880, 0, 40, 1080, 1880, 1060, true, true)]
    public void TrayMenuOpensAwayFromVisibleAutoHideTaskbar(int x, int y, int barX, int barY, int barWidth,
        int barHeight, int menuX, int menuY, bool right, bool bottom)
    {
        var monitor = new Rectangle(0, 0, 1920, 1080);
        Assert.Equal((new Point(menuX, menuY), right, bottom), TrayMenu.Anchor(new Point(x, y),
            monitor, monitor, new Rectangle(barX, barY, barWidth, barHeight)));
    }

    [Theory]
    [InlineData(0x0419, true)]
    [InlineData(0x0819, true)]
    [InlineData(0x0409, false)]
    [InlineData(0x0425, false)]
    public void RussianLanguageUsesThePrimaryWindowsLanguageId(ushort lang, bool russian) =>
        Assert.Equal(russian, Texts.IsRussianLanguage(lang));
}
