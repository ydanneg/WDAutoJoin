using System.Security;
using System.Runtime.InteropServices;

namespace WardogsSlotSpot;

internal sealed class SettingsForm : Form
{
    private readonly ComboBox stop = new() { DropDownStyle = ComboBoxStyle.DropDownList, Width = 165 };
    private readonly ComboBox selection = new() { DropDownStyle = ComboBoxStyle.DropDownList, Width = 165 };
    private readonly CheckBox startup = new() { AutoSize = true, Text = Texts.Get("startup_label") };
    private readonly System.Windows.Forms.Timer refresh = new() { Interval = 1000 };
    private readonly Dictionary<string, TimingRow> timingRows = new();
    private bool refreshing;

    private sealed record TimingRow(NumericUpDown Minimum, NumericUpDown Maximum)
    {
        internal DelayRange Value => new((int)Minimum.Value, (int)Maximum.Value);

        internal void Set(DelayRange range)
        {
            Minimum.Value = range.MinimumMs;
            Maximum.Value = range.MaximumMs;
        }
    }

    internal SettingsForm(AppSettings settings, Action<AppSettings> save)
    {
        Text = $"{Program.AppName} · {Texts.Get("settings_title")}";
        FormBorderStyle = FormBorderStyle.FixedDialog;
        StartPosition = FormStartPosition.CenterScreen;
        AutoSize = true;
        AutoSizeMode = AutoSizeMode.GrowAndShrink;
        MaximizeBox = false;
        MinimizeBox = false;
        AutoScaleMode = AutoScaleMode.Font;

        stop.Items.AddRange(BuildConfig.StopKeys);
        stop.SelectedItem = settings.StopShortcut;
        selection.Items.AddRange(BuildConfig.SelectionKeys.Select(modifier => Texts.Get("selection_shortcut", modifier))
            .ToArray());
        selection.SelectedIndex = Array.IndexOf(BuildConfig.SelectionKeys, settings.SelectionModifier);

        var panel = new TableLayoutPanel { AutoSize = true, ColumnCount = 2, Padding = new Padding(16) };
        panel.Controls.Add(new Label { AutoSize = true, Text = Texts.Get("selection_label"), Anchor = AnchorStyles.Left }, 0, 0);
        panel.Controls.Add(selection, 1, 0);
        panel.Controls.Add(new Label { AutoSize = true, Text = Texts.Get("stop_label"), Anchor = AnchorStyles.Left }, 0, 1);
        panel.Controls.Add(stop, 1, 1);
        panel.Controls.Add(startup, 0, 2);
        panel.SetColumnSpan(startup, 2);
        var advanced = new CheckBox { AutoSize = true, Text = Texts.Get("advanced_settings") };
        panel.Controls.Add(advanced, 0, 3);
        panel.SetColumnSpan(advanced, 2);
        GroupBox timingPanel = CreateTimingPanel(settings.ClickTiming);
        timingPanel.Visible = false;
        panel.Controls.Add(timingPanel, 0, 4);
        panel.SetColumnSpan(timingPanel, 2);
        advanced.CheckedChanged += (_, _) => timingPanel.Visible = advanced.Checked;
        var apply = new Button { Text = Texts.Get("save"), AutoSize = true, Anchor = AnchorStyles.Right };
        panel.Controls.Add(apply, 1, 5);
        Controls.Add(panel);
        AcceptButton = apply;

        apply.Click += (_, _) =>
        {
            foreach (var (key, row) in timingRows)
            {
                if (row.Value.IsValid())
                    continue;
                advanced.Checked = true;
                MessageBox.Show(this, Texts.Get("delay_range_error", Texts.Get(key)), Program.AppName,
                    MessageBoxButtons.OK, MessageBoxIcon.Warning);
                row.Maximum.Focus();
                return;
            }
            try
            {
                save(settings with
                {
                    StopShortcut = (string)stop.SelectedItem!,
                    SelectionModifier = BuildConfig.SelectionKeys[selection.SelectedIndex],
                    ClickTiming = new ClickTimingSettings
                    {
                        Reaction = timingRows["delay_reaction"].Value,
                        Hold = timingRows["delay_hold"].Value,
                        Release = timingRows["delay_release"].Value,
                        Retry = timingRows["delay_retry"].Value,
                    },
                });
                Close();
            }
            catch (Exception error) when (error is IOException or UnauthorizedAccessException)
            {
                ShowError("save_settings_error", error);
            }
        };
        startup.CheckedChanged += async (_, _) => await ToggleStartupAsync();
        refresh.Tick += async (_, _) => await RefreshStartupAsync();
        Shown += async (_, _) => await RefreshStartupAsync();
        refresh.Start();
    }

    private GroupBox CreateTimingPanel(ClickTimingSettings timing)
    {
        var group = new GroupBox
        {
            Text = Texts.Get("click_timing"), AutoSize = true,
            AutoSizeMode = AutoSizeMode.GrowAndShrink, Padding = new Padding(10),
        };
        var table = new TableLayoutPanel { AutoSize = true, ColumnCount = 3, Dock = DockStyle.Fill };
        table.Controls.Add(new Label { AutoSize = true, Text = Texts.Get("delay_minimum") }, 1, 0);
        table.Controls.Add(new Label { AutoSize = true, Text = Texts.Get("delay_maximum") }, 2, 0);
        AddTimingRow(table, "delay_reaction", timing.Reaction);
        AddTimingRow(table, "delay_hold", timing.Hold, 1);
        AddTimingRow(table, "delay_release", timing.Release);
        AddTimingRow(table, "delay_retry", timing.Retry, 1);
        var help = new Label
        {
            AutoSize = true, MaximumSize = new Size(480, 0), Text = Texts.Get("delay_help"),
            Margin = new Padding(3, 10, 3, 8),
        };
        table.Controls.Add(help, 0, 5);
        table.SetColumnSpan(help, 3);
        var reset = new Button { AutoSize = true, Text = Texts.Get("reset_delays"), Anchor = AnchorStyles.Right };
        reset.Click += (_, _) =>
        {
            timingRows["delay_reaction"].Set(ClickTimingSettings.Defaults.Reaction);
            timingRows["delay_hold"].Set(ClickTimingSettings.Defaults.Hold);
            timingRows["delay_release"].Set(ClickTimingSettings.Defaults.Release);
            timingRows["delay_retry"].Set(ClickTimingSettings.Defaults.Retry);
        };
        table.Controls.Add(reset, 0, 6);
        table.SetColumnSpan(reset, 3);
        group.Controls.Add(table);
        return group;
    }

    private void AddTimingRow(TableLayoutPanel table, string key, DelayRange range, int minimum = 0)
    {
        var row = new TimingRow(
            new NumericUpDown { Minimum = minimum, Maximum = DelayRange.LimitMs, Width = 90 },
            new NumericUpDown { Minimum = minimum, Maximum = DelayRange.LimitMs, Width = 90 });
        row.Set(range);
        timingRows.Add(key, row);
        int index = timingRows.Count;
        table.Controls.Add(new Label { AutoSize = true, Text = Texts.Get(key), Anchor = AnchorStyles.Left }, 0, index);
        table.Controls.Add(row.Minimum, 1, index);
        table.Controls.Add(row.Maximum, 2, index);
    }

    private static bool IsStartupError(Exception error) =>
        error is IOException or UnauthorizedAccessException or SecurityException or COMException;

    private async Task ToggleStartupAsync()
    {
        if (refreshing)
            return;
        refreshing = true;
        startup.Enabled = false;
        try
        {
            await Startup.SetEnabledAsync(startup.Checked);
        }
        catch (Exception error) when (IsStartupError(error))
        {
            if (!IsDisposed)
                ShowError("startup_error", error);
        }
        finally
        {
            refreshing = false;
        }
        await RefreshStartupAsync();
    }

    private async Task RefreshStartupAsync()
    {
        if (refreshing || IsDisposed)
            return;
        refreshing = true;
        try
        {
            Startup.Status status = await Startup.GetStatusAsync();
            if (IsDisposed)
                return;
            startup.Checked = status.Enabled;
            startup.Enabled = status.CanChange;
            startup.Text = Texts.Get(status.CanChange ? "startup_label" : "startup_managed");
        }
        catch (Exception error) when (IsStartupError(error))
        {
            if (!IsDisposed)
                startup.Enabled = false;
        }
        finally
        {
            refreshing = false;
        }
    }

    private void ShowError(string key, Exception error)
    {
        Program.Log(error);
        MessageBox.Show(this, Texts.Get(key, error.Message), Program.AppName, MessageBoxButtons.OK, MessageBoxIcon.Error);
    }

    protected override void Dispose(bool disposing)
    {
        if (disposing)
            refresh.Dispose();
        base.Dispose(disposing);
    }
}
