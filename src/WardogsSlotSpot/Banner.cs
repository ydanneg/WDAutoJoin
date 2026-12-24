namespace WardogsSlotSpot;

internal sealed class Banner : Form
{
    private readonly bool excludeFromCapture;
    private Color teamColor;
    private string status = "";

    internal Banner(bool excludeFromCapture = true)
    {
        this.excludeFromCapture = excludeFromCapture;
        AutoScaleMode = AutoScaleMode.None;
        FormBorderStyle = FormBorderStyle.None;
        ShowInTaskbar = false;
        StartPosition = FormStartPosition.Manual;
        TopMost = true;
        Size = BuildConfig.BannerSize;
        Cursor = Cursors.SizeAll;
        DoubleBuffered = true;
    }

    protected override void OnHandleCreated(EventArgs e)
    {
        base.OnHandleCreated(e);
        // Normally exclude the banner even when dragged over the card row.
        // An explicit capture session allows a real screenshot of the overlay.
        if (!Native.SetWindowDisplayAffinity(Handle, excludeFromCapture ? 0x11u : 0u))
            Program.Log(new System.ComponentModel.Win32Exception());
    }

    protected override bool ShowWithoutActivation => true;

    protected override CreateParams CreateParams
    {
        get
        {
            CreateParams parameters = base.CreateParams;
            parameters.ExStyle |= Native.OverlayStyle;
            return parameters;
        }
    }

    protected override void WndProc(ref Message message)
    {
        if (message.Msg == Native.MouseActivate)
        {
            message.Result = Native.NoActivate;
            return;
        }
        base.WndProc(ref message);
    }

    internal void SetStatus(Color color, string text)
    {
        if (color == teamColor && text == status)
            return;
        teamColor = color;
        status = text;
        Invalidate();
    }

    internal void Place(Point desiredPosition)
    {
        var target = new Rectangle(desiredPosition, BuildConfig.BannerSize);
        Point position = KeepVisible(desiredPosition, Screen.FromRectangle(target).WorkingArea);
        if (Location != position)
            Location = position;
        if (!Visible)
            Show();
    }

    internal static Point Position(Rectangle client, Rectangle cards, Point? offset)
    {
        Point relative = offset ?? new Point((cards.Left + cards.Right - BuildConfig.BannerSize.Width) / 2,
            cards.Bottom + 8);
        return new Point(client.X + relative.X, client.Y + relative.Y);
    }

    internal static Point KeepVisible(Point position, Rectangle workArea) => new(
        Math.Clamp(position.X, workArea.Left, Math.Max(workArea.Left, workArea.Right - BuildConfig.BannerSize.Width)),
        Math.Clamp(position.Y, workArea.Top, Math.Max(workArea.Top, workArea.Bottom - BuildConfig.BannerSize.Height)));

    protected override void OnPaint(PaintEventArgs e)
    {
        e.Graphics.Clear(Color.FromArgb(32, 32, 32));
        e.Graphics.DrawRectangle(Pens.DarkGray, 0, 0, ClientSize.Width - 1, ClientSize.Height - 1);
        using var fill = new SolidBrush(teamColor);
        e.Graphics.FillEllipse(fill, 8, 8, 14, 14);
        e.Graphics.DrawEllipse(Pens.Black, 8, 8, 14, 14);
        TextRenderer.DrawText(e.Graphics, status, Font, new Rectangle(30, 0, ClientSize.Width - 34, ClientSize.Height),
            Color.White, TextFormatFlags.Left | TextFormatFlags.VerticalCenter | TextFormatFlags.EndEllipsis
            | TextFormatFlags.SingleLine | TextFormatFlags.NoPrefix);
    }
}
