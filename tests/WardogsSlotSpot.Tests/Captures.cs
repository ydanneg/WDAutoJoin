using System.Drawing.Imaging;
using WardogsSlotSpot;

namespace WardogsSlotSpot.Tests;

internal static class Captures
{
    internal static readonly Point[] Centers = [new(120, 200), new(320, 200), new(520, 200)];
    internal static readonly string[] Names = ["b0r1g0", "b1r0g0", "b1r0g1", "b1r1g1"];
    internal static readonly Color[] Dim = [Color.FromArgb(21, 52, 74), Color.FromArgb(71, 23, 17), Color.FromArgb(11, 53, 27)];

    internal static bool Available(string capture, int team) => capture[team * 2 + 1] == '1';

    internal static Bitmap Load(string name, double scale = 1)
    {
        using var source = new Bitmap(Path.Combine(AppContext.BaseDirectory, "Fixtures", $"{name}.png"));
        return CardDetection.Resize(source, new Rectangle(Point.Empty, source.Size),
            new Size(Scale(source.Width, scale), Scale(source.Height, scale)));
    }

    internal static Point Scale(Point point, double scale) => new(Scale(point.X, scale), Scale(point.Y, scale));
    private static int Scale(int value, double scale) => (int)Math.Round(value * scale);

    internal static Bitmap Crop(Bitmap source, CardWatch watch) =>
        source.Clone(watch.CaptureBox, PixelFormat.Format24bppRgb);

    internal static Bitmap Filter(Bitmap source, double gain = 1, int offset = 0, double gamma = 1)
    {
        var result = new Bitmap(source.Width, source.Height, PixelFormat.Format24bppRgb);
        byte[] values = Enumerable.Range(0, 256).Select(value =>
            (byte)Math.Clamp(Math.Round(gain * 255 * Math.Pow(value / 255.0, gamma) + offset), 0, 255)).ToArray();
        // Precompute the channel transform; this is fixture setup, not the capture path.
        var data = result.LockBits(new Rectangle(Point.Empty, result.Size),
            ImageLockMode.WriteOnly, PixelFormat.Format24bppRgb);
        try
        {
            var row = new byte[data.Stride];
            for (int y = 0; y < source.Height; y++)
            {
                for (int x = 0; x < source.Width; x++)
                {
                    Color pixel = source.GetPixel(x, y);
                    row[3 * x] = values[pixel.B];
                    row[3 * x + 1] = values[pixel.G];
                    row[3 * x + 2] = values[pixel.R];
                }
                System.Runtime.InteropServices.Marshal.Copy(row, 0, data.Scan0 + y * data.Stride, row.Length);
            }
        }
        finally
        {
            result.UnlockBits(data);
        }
        return result;
    }

    internal static (Bitmap Image, Rectangle[] Cards) Dialog(double scale = 1, Color[]? levels = null,
        bool hover = true, Point? origin = null)
    {
        Point start = origin ?? new Point(791, 504);
        var image = new Bitmap(Scale(2048, scale), Scale(1152, scale), PixelFormat.Format24bppRgb);
        using Graphics graphics = Graphics.FromImage(image);
        graphics.Clear(Color.FromArgb(24, 24, 24));
        using var hoverBrush = new SolidBrush(Color.FromArgb(89, 47, 43));
        using var pen = new Pen(Color.FromArgb(85, 85, 85));
        var cards = new Rectangle[3];
        for (int team = 0; team < 3; team++)
        {
            int left = Scale(start.X + team * 160, scale), top = Scale(start.Y, scale);
            var card = new Rectangle(left, top, Scale(145, scale), Scale(190, scale));
            cards[team] = card;
            graphics.FillRectangle(hover && team == 1 ? hoverBrush : Brushes.Black, card);
            graphics.DrawRectangle(pen, card);
            int x = left + Scale(32, scale), y = top + Scale(25, scale), size = Scale(82, scale);
            using var color = new SolidBrush((levels ?? Dim)[team]);
            switch (team)
            {
                case 0:
                    graphics.FillRectangle(color, x, y, size + 1, size + 1);
                    graphics.FillRectangle(Brushes.Black, x + size / 3, y + size / 3,
                        2 * size / 3 - size / 3 + 1, 2 * size / 3 - size / 3 + 1);
                    graphics.FillRectangle(Brushes.Black, x + size / 2, y, 2, size + 1);
                    break;
                case 1:
                    graphics.FillPolygon(color, new Point[] { new(x, y), new(x + size, y), new(x + size / 2, y + size) });
                    graphics.FillPolygon(Brushes.Black,
                        new Point[] { new(x + size / 4, y), new(x + size / 2, y + size / 2), new(x + 3 * size / 4, y) });
                    break;
                case 2:
                    graphics.FillEllipse(color, x, y, size + 1, size + 1);
                    graphics.FillEllipse(Brushes.Black, x + size / 3, y + size / 3,
                        2 * size / 3 - size / 3 + 1, 2 * size / 3 - size / 3 + 1);
                    break;
            }
            graphics.DrawString("32", SystemFonts.DefaultFont, color, left + Scale(62, scale), top + Scale(156, scale));
        }
        return (image, cards);
    }
}
