using System.Drawing.Drawing2D;
using System.Drawing.Imaging;

namespace WardogsSlotSpot;

internal sealed record CardLayout(Rectangle[] Cards, Rectangle[] Emblems)
{
    internal int TeamAt(Point position) => Array.FindIndex(Cards, card => card.Contains(position));
}

internal static class CardDetection
{
    // The adjacent low bands separate a dim emblem from resampled hover edges.
    private static readonly int[] Thresholds = [8, 24, 48, 52, 80, 120];

    private static int ColorTeam(int r, int g, int b, out int chroma)
    {
        chroma = Math.Max(r, Math.Max(g, b)) - Math.Min(r, Math.Min(g, b));
        if (chroma < 8)
            return -1;

        // Channel differences survive brightness offsets, and the top two
        // channels of a blue emblem can clip together under high contrast.
        if (b >= g && g > r && g - r >= chroma * .3)
            return 0;
        if (r > Math.Max(g, b) && Math.Abs(g - b) <= chroma * .35)
            return 1;
        if (g > b && b >= r && b - r <= chroma * .6)
            return 2;
        return -1;
    }

    internal static CardLayout Detect(Bitmap image, Point position)
    {
        double scale = Math.Min(1, Math.Min(960.0 / image.Width, 720.0 / image.Height));
        using Bitmap small = Resize(image, new Rectangle(Point.Empty, image.Size),
            new Size(Math.Max(1, Round(image.Width * scale)), Math.Max(1, Round(image.Height * scale))));
        double sx = (double)small.Width / image.Width;
        double sy = (double)small.Height / image.Height;
        var candidates = FindCandidates(small);

        CardLayout? best = null;
        int bestHeight = 0;
        foreach (Rectangle blue in candidates[0])
        foreach (Rectangle red in candidates[1])
        foreach (Rectangle green in candidates[2])
        {
            Rectangle[] emblems = [blue, red, green];
            int[] heights = emblems.Select(box => box.Height).Order().ToArray();
            int height = heights[1];
            if (height <= bestHeight || heights[2] > heights[0] * 1.5)
                continue;

            double[] centers = emblems.Select(box => (box.Left + box.Right) / 2.0).ToArray();
            double[] vertical = emblems.Select(box => (box.Top + box.Bottom) / 2.0).ToArray();
            double firstGap = centers[1] - centers[0];
            double secondGap = centers[2] - centers[1];
            double step = (firstGap + secondGap) / 2;
            if (Math.Min(firstGap, secondGap) <= 0 || Math.Abs(firstGap - secondGap) > step * .15
                || step <= 1.4 * height || step >= 2.8 * height
                || vertical.Max() - vertical.Min() > height * .2)
                continue;

            double top = emblems.Select(box => box.Top).Order().ElementAt(1) - height * .3;
            double bottom = top + step * 1.19;
            Rectangle[] cards = centers.Select(x => Rectangle.FromLTRB(
                Round((x - step * .455) / sx), Round(top / sy),
                Round((x + step * .455) / sx), Round(bottom / sy))).ToArray();
            if (cards.Any(box => !new Rectangle(Point.Empty, image.Size).Contains(box)))
                continue;

            var layout = new CardLayout(cards, emblems.Select(box => Rectangle.FromLTRB(
                Round(box.Left / sx), Round(box.Top / sy),
                Round(box.Right / sx), Round(box.Bottom / sy))).ToArray());
            if (layout.TeamAt(position) >= 0)
            {
                best = layout;
                bestHeight = height;
            }
        }

        return best ?? throw new ArgumentException(Texts.Get("cards_not_found"));
    }

    private static unsafe Rectangle[][] FindCandidates(Bitmap image)
    {
        // Search several strengths so a hover fill cannot hide a stronger emblem.
        var rows = new List<int>?[3, Thresholds.Length, image.Height];
        BitmapData data = image.LockBits(new Rectangle(Point.Empty, image.Size),
            ImageLockMode.ReadOnly, PixelFormat.Format24bppRgb);
        try
        {
            for (int y = 0; y < image.Height; y++)
            {
                byte* pixel = (byte*)data.Scan0 + y * data.Stride;
                for (int x = 0; x < image.Width; x++, pixel += 3)
                {
                    int team = ColorTeam(pixel[2], pixel[1], pixel[0], out int chroma);
                    if (team < 0)
                        continue;
                    for (int band = 0; band < Thresholds.Length && chroma >= Thresholds[band]; band++)
                        (rows[team, band, y] ??= []).Add(x);
                }
            }
        }
        finally
        {
            image.UnlockBits(data);
        }

        var candidates = new Rectangle[3][];
        for (int team = 0; team < candidates.Length; team++)
        {
            var boxes = new Dictionary<Rectangle, int>();
            for (int band = 0; band < Thresholds.Length; band++)
            {
                int hue = team;
                int strength = band;
                var occupied = Enumerable.Range(0, image.Height)
                    .Where(y => rows[hue, strength, y] is { Count: >= 2 });
                foreach (List<int> group in Groups(occupied, 3))
                {
                    int top = group[0], bottom = group[^1] + 1;
                    int height = bottom - top;
                    if (height < 10)
                        continue; // Player-count digits are not emblems.

                    var columns = new int[image.Width];
                    foreach (int y in group)
                    foreach (int x in rows[team, band, y]!)
                        columns[x]++;

                    var occupiedColumns = Enumerable.Range(0, columns.Length).Where(x => columns[x] >= 2);
                    foreach (List<int> span in Groups(occupiedColumns, Math.Max(3, height * .35)))
                    {
                        int left = span[0], right = span[^1] + 1;
                        int width = right - left;
                        int count = span.Sum(x => columns[x]);
                        if (width < .45 * height || width > 1.8 * height || count <= height * height * .08)
                            continue;

                        var box = Rectangle.FromLTRB(left, top, right, bottom);
                        boxes[box] = Math.Max(count, boxes.GetValueOrDefault(box));
                    }
                }
            }
            candidates[team] = boxes.OrderByDescending(pair => pair.Value).Take(8)
                .Select(pair => pair.Key).ToArray();
        }
        return candidates;
    }

    private static IEnumerable<List<int>> Groups(IEnumerable<int> values, double gap)
    {
        List<int> group = [];
        foreach (int value in values)
        {
            if (group.Count > 0 && value - group[^1] > gap)
            {
                yield return group;
                group = [];
            }
            group.Add(value);
        }
        if (group.Count > 0)
            yield return group;
    }

    internal static unsafe (double Level, int Count) EmblemSignal(Bitmap image, Rectangle box, int team)
    {
        Size thumbnail = ThumbnailSize(box.Size, 64);
        // A level histogram gives exact percentiles without sorting the pixels.
        Span<int> levels = stackalloc int[256];
        levels.Clear();
        int count = 0;
        using Bitmap crop = Resize(image, box, thumbnail);
        BitmapData data = crop.LockBits(new Rectangle(Point.Empty, thumbnail),
            ImageLockMode.ReadOnly, PixelFormat.Format24bppRgb);
        try
        {
            for (int y = 0; y < crop.Height; y++)
            {
                byte* pixel = (byte*)data.Scan0 + y * data.Stride;
                for (int x = 0; x < crop.Width; x++, pixel += 3)
                {
                    if (ColorTeam(pixel[2], pixel[1], pixel[0], out int chroma) != team)
                        continue;
                    levels[chroma]++;
                    count++;
                }
            }
        }
        finally
        {
            crop.UnlockBits(data);
        }

        if (count == 0)
            return (0, 0);
        // The upper tenth locates the emblem without letting a few cursor
        // pixels or the weaker hover background determine the cutoff.
        int cutoff = (int)Math.Ceiling(LevelAt(levels, (int)((count - 1) * .9)) * .6);
        int emblemCount = 0;
        for (int level = cutoff; level < levels.Length; level++)
            emblemCount += levels[level];

        var emblemLevels = levels[cutoff..];
        double median = (LevelAt(emblemLevels, (emblemCount - 1) / 2)
            + LevelAt(emblemLevels, emblemCount / 2)) / 2.0 + cutoff;
        return (median, emblemCount);
    }

    private static int LevelAt(ReadOnlySpan<int> levels, int index)
    {
        for (int level = 0; level < levels.Length; level++)
        {
            index -= levels[level];
            if (index < 0)
                return level;
        }
        throw new ArgumentOutOfRangeException(nameof(index));
    }

    private static Size ThumbnailSize(Size original, int limit)
    {
        if (original.Width <= limit && original.Height <= limit)
            return original;
        double ratio = (double)original.Width / original.Height;
        if (ratio >= 1)
        {
            double height = limit / ratio;
            int low = Math.Max(1, (int)Math.Floor(height));
            int high = (int)Math.Ceiling(height);
            return new Size(limit, Math.Abs(ratio - (double)limit / low)
                <= Math.Abs(ratio - (double)limit / high) ? low : high);
        }
        double width = limit * ratio;
        int lower = Math.Max(1, (int)Math.Floor(width));
        int higher = (int)Math.Ceiling(width);
        return new Size(Math.Abs(ratio - (double)lower / limit)
            <= Math.Abs(ratio - (double)higher / limit) ? lower : higher, limit);
    }

    internal static Bitmap Resize(Bitmap image, Rectangle source, Size size)
    {
        if (size == source.Size)
            return image.Clone(source, PixelFormat.Format24bppRgb);

        var bitmap = new Bitmap(size.Width, size.Height, PixelFormat.Format24bppRgb);
        try
        {
            using Graphics graphics = Graphics.FromImage(bitmap);
            graphics.InterpolationMode = InterpolationMode.HighQualityBicubic;
            graphics.PixelOffsetMode = PixelOffsetMode.Half;
            using var attributes = new ImageAttributes();
            attributes.SetWrapMode(WrapMode.TileFlipXY);
            graphics.DrawImage(image, new Rectangle(Point.Empty, size), source.X, source.Y,
                source.Width, source.Height, GraphicsUnit.Pixel, attributes);
            return bitmap;
        }
        catch
        {
            bitmap.Dispose();
            throw;
        }
    }

    private static int Round(double value) => (int)Math.Round(value);
}
