namespace WardogsSlotSpot.Tests;

public sealed class ClickTimingTests
{
    [Fact]
    public void RangesIncludeBothEndpointsAndFixedDelaysDoNotUseRandomness()
    {
        var range = new DelayRange(10, 100);
        Assert.Equal(10, range.Sample(new EndpointRandom(false)));
        Assert.Equal(100, range.Sample(new EndpointRandom(true)));
        Assert.Equal(0, new DelayRange(0, 0).Sample(new EndpointRandom(true)));
        Assert.Equal(10000, new DelayRange(10000, 10000).Sample());
    }

    [Theory]
    [InlineData("{}")]
    [InlineData("{\"click_timing\":null}")]
    [InlineData("{\"click_timing\":{\"reaction\":[-1,2],\"hold\":[0,30],\"release\":[40,20],\"retry\":[1,10001]}}")]
    [InlineData("{\"click_timing\":{\"reaction\":[1.5,2],\"hold\":[30],\"release\":\"30\",\"retry\":[true,100]}}")]
    public void MissingOrMalformedTimingUsesSafeDefaults(string json)
    {
        WithSettingsFile(path =>
        {
            File.WriteAllText(path, json);
            Assert.Equal(ClickTimingSettings.Defaults, AppSettings.Load(path).ClickTiming);
        });
    }

    [Fact]
    public void ValidRangesRoundTripWithShortcutsAndOffsetAndInvalidRangesDefaultIndividually()
    {
        WithSettingsFile(path =>
        {
            var settings = AppSettings.Defaults with
            {
                StopShortcut = "Ctrl+Alt+F12", SelectionModifier = "Alt+Shift", OverlayOffset = new Point(-10, 30),
                ClickTiming = new ClickTimingSettings
                {
                    Reaction = new(0, 500), Hold = new(20, 90), Release = new(0, 100), Retry = new(125, 10000),
                },
            };
            settings.Save(path);
            Assert.Equal(settings, AppSettings.Load(path));
            Assert.False(File.Exists(Path.ChangeExtension(path, ".tmp")));
            File.WriteAllText(path, """{"click_timing":{"reaction":[50,100],"hold":[0,0],"release":[0,0],"retry":[1,1]}}""");
            Assert.Equal(new ClickTimingSettings
            {
                Reaction = new(50, 100), Release = new(0, 0), Retry = new(1, 1),
            }, AppSettings.Load(path).ClickTiming);
        });
    }

    [Fact]
    public void InvalidTimingCannotOverwriteSavedSettings()
    {
        WithSettingsFile(path =>
        {
            AppSettings.Defaults.Save(path);
            var invalid = AppSettings.Defaults with { ClickTiming = new() { Hold = new(0, 0) } };
            Assert.Throws<ArgumentOutOfRangeException>(() => invalid.Save(path));
            Assert.Equal(AppSettings.Defaults, AppSettings.Load(path));
        });
    }

    [Fact]
    public void SavedFixedDelaysAreNotReplacedByRandomizedDefaults()
    {
        WithSettingsFile(path =>
        {
            File.WriteAllText(path, """{"click_timing":{"reaction":[0,0],"hold":[30,30],"release":[30,30],"retry":[125,125]}}""");
            var expected = new ClickTimingSettings
            {
                Reaction = new(0, 0), Hold = new(30, 30), Release = new(30, 30), Retry = new(125, 125),
            };
            AppSettings settings = AppSettings.Load(path);
            Assert.Equal(expected, settings.ClickTiming);
            settings.Save(path);
            Assert.Equal(expected, AppSettings.Load(path).ClickTiming);
        });
    }

    [Fact]
    public void RandomHoldAndCursorReturnStayWithinBoundsAcrossRepeatedClicks()
    {
        int milliseconds = 0;
        double Clock() => milliseconds / 1000.0;
        var original = new Point(5, 6);
        var target = new Point(20, 30);
        Point cursor = original;
        var events = new List<(bool Down, int Time)>();
        var timing = new ClickTimingSettings { Hold = new(10, 30), Release = new(0, 20) };
        var click = new JoinClick(() => cursor, value => cursor = value,
            down => events.Add((down, milliseconds)), Clock, timing: timing);

        for (int attempt = 0; attempt < 30; attempt++)
        {
            milliseconds = 0;
            events.Clear();
            click.Start(target);
            Assert.Equal(target, cursor);
            while (click.Active && milliseconds < 100)
            {
                milliseconds++;
                click.Advance();
            }
            Assert.False(click.Active);
            Assert.Equal(2, events.Count);
            Assert.Equal((true, 0), events[0]);
            Assert.False(events[1].Down);
            // One extra millisecond allows the next tick to cross a floating-point deadline.
            Assert.InRange(events[1].Time, 10, 31);
            Assert.InRange(milliseconds - events[1].Time, 0, 21);
            Assert.Equal(original, cursor);
        }
    }

    private static void WithSettingsFile(Action<string> check)
    {
        string folder = Path.Combine(Path.GetTempPath(), $"WardogsSlotSpot.TimingTests-{Guid.NewGuid():N}");
        Directory.CreateDirectory(folder);
        try { check(Path.Combine(folder, "settings.json")); }
        finally { Directory.Delete(folder, recursive: true); }
    }

    private sealed class EndpointRandom(bool maximum) : Random
    {
        public override int Next(int minValue, int maxValue) => maximum ? maxValue - 1 : minValue;
    }
}
