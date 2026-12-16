using System.Drawing.Imaging;

namespace WardogsSlotSpot.Tests;

public sealed class DetectionTests
{
    [Theory]
    [InlineData(.5)]
    [InlineData(.75)]
    [InlineData(1)]
    [InlineData(1.5)]
    public void SelectionIncludesUncoloredCardAreas(double scale)
    {
        foreach (Color[] levels in new[] { Captures.Dim, BuildConfig.TeamColors })
        {
            var (image, cards) = Captures.Dialog(scale, levels);
            using (image)
            {
                for (int team = 0; team < cards.Length; team++)
                {
                    Rectangle card = cards[team];
                    Point[] points =
                    [
                        new(card.Left + 8, card.Top + (int)(90 * scale)),
                        new(card.Left + card.Width / 2, card.Top + (int)(60 * scale)),
                        new(card.Left + 8, card.Top + 4),
                        new(card.Right - 8, card.Bottom - 8),
                    ];
                    foreach (Point point in points)
                    {
                        var error = Record.Exception(() => Assert.Equal(team, CardDetection.Detect(image, point).TeamAt(point)));
                        Assert.True(error is null, $"Team {team} at {point}, scale {scale}, dim={levels == Captures.Dim}, card {card}: {error?.Message}");
                    }
                }
            }
        }
    }

    [Fact]
    public void RejectsGapsBackgroundMissingTeamsAndYellowDecoys()
    {
        var (image, cards) = Captures.Dialog(hover: false);
        using (image)
        {
            foreach (Point point in new Point[] { new(20, 20), new(940, 600), new(1024, 450), new(1024, 720) })
                Assert.Throws<ArgumentException>(() => CardDetection.Detect(image, point));
            using (Graphics graphics = Graphics.FromImage(image))
                graphics.FillRectangle(Brushes.Black, cards[2]);
            Assert.Throws<ArgumentException>(() => CardDetection.Detect(image, new Point(820, 600)));
            using (Graphics graphics = Graphics.FromImage(image))
            using (var yellow = new SolidBrush(Color.FromArgb(190, 200, 0)))
                graphics.FillRectangle(yellow, cards[2]);
            Assert.Throws<ArgumentException>(() => CardDetection.Detect(image, new Point(820, 600)));
        }
    }

    [Fact]
    public void LayoutCanMoveAndHoverIsNotAnEmblem()
    {
        var (image, _) = Captures.Dialog(origin: new Point(250, 200));
        using (image)
        {
            var point = new Point(610, 350);
            CardLayout layout = CardDetection.Detect(image, point);
            Assert.Equal(2, layout.TeamAt(point));
            Assert.True(layout.Emblems[1].Height < 100);
        }
    }

    [Theory]
    [InlineData(.5)]
    [InlineData(.75)]
    [InlineData(1)]
    [InlineData(1.5)]
    public void DetectsRealCardsAndAvailabilityAtMultipleScales(double scale)
    {
        foreach (string name in Captures.Names)
        {
            using Bitmap image = Captures.Load(name, scale);
            for (int team = 0; team < 3; team++)
            {
                Point position = Captures.Scale(Captures.Centers[team], scale);
                CheckSelection(name, team, image, position);
            }
        }
    }

    [Fact]
    public void DetectsFullWindowBeforeMonitoringTheNativeResolutionCrop()
    {
        var origin = new Point(960, 540);
        foreach (string name in Captures.Names)
        {
            using Bitmap capture = Captures.Load(name);
            using var image = new Bitmap(2560, 1440, PixelFormat.Format24bppRgb);
            using (Graphics graphics = Graphics.FromImage(image))
            {
                graphics.Clear(Color.FromArgb(24, 24, 24));
                graphics.DrawImageUnscaled(capture, origin);
            }
            for (int team = 0; team < 3; team++)
            {
                Point position = Captures.Centers[team];
                position.Offset(origin);
                CheckSelection(name, team, image, position);
            }
        }
    }

    [Theory]
    [InlineData(1, 0, 1)]
    [InlineData(1, 80, 1)]
    [InlineData(1, -25, 1)]
    [InlineData(.6, 20, 1)]
    [InlineData(1.4, 40, 1)]
    [InlineData(1.6, -40, 1)]
    [InlineData(2, -25, 1)]
    [InlineData(1, 0, .5)]
    [InlineData(1, 0, 1.6)]
    public void RealCaptureTransitionsPreserveOnlyTheSelectedTeamsAvailability(double gain, int offset, double gamma)
    {
        foreach (double scale in new[] { .5, 1, 1.5 })
        {
            var images = new Dictionary<string, Bitmap>();
            try
            {
                foreach (string name in Captures.Names)
                {
                    using Bitmap original = Captures.Load(name, scale);
                    images.Add(name, Captures.Filter(original, gain, offset, gamma));
                }
                foreach (var (initial, image) in images)
                {
                    CardLayout layout = CardDetection.Detect(image, Captures.Scale(Captures.Centers[0], scale));
                    foreach (var (following, next) in images)
                    for (int team = 0; team < 3; team++)
                    {
                        Point position = Captures.Scale(Captures.Centers[team], scale);
                        Assert.Equal(team, layout.TeamAt(position));
                        var watch = new CardWatch(1, team, layout, image, position);
                        Assert.Equal(Captures.Available(initial, team), watch.Ready);
                        using Bitmap crop = Captures.Crop(next, watch);
                        WatchAction expected = Captures.Available(following, team) ? WatchAction.Click : WatchAction.Wait;
                        for (int sample = 0; sample < 3; sample++)
                        {
                            WatchAction actual = watch.Observe(crop, 100 + sample * .06);
                            Assert.True(expected == actual, $"{initial} -> {following}, team {team}, scale {scale}, sample {sample}: expected {expected}, got {actual}");
                            Assert.Null(watch.MissingSince);
                        }
                    }
                }
            }
            finally
            {
                foreach (Bitmap image in images.Values)
                    image.Dispose();
            }
        }
    }

    private static void CheckSelection(string name, int team, Bitmap image, Point position)
    {
        CardLayout layout = CardDetection.Detect(image, position);
        Assert.Equal(team, layout.TeamAt(position));
        var watch = new CardWatch(1, team, layout, image, position);
        bool available = Captures.Available(name, team);
        Assert.Equal(available, watch.Ready);
        Assert.Equal(position, watch.ClickPosition);
        Assert.Equal(image.Size, watch.WindowSize);
        using Bitmap crop = Captures.Crop(image, watch);
        Assert.Equal(available ? WatchAction.Click : WatchAction.Wait, watch.Observe(crop, 100));
        Assert.Null(watch.MissingSince);
    }
}
