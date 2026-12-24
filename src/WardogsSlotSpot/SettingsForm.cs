using System.Security;
using System.Runtime.InteropServices;

namespace WardogsSlotSpot;

internal sealed class SettingsForm : Form
{
    private readonly ComboBox stop = new() { DropDownStyle = ComboBoxStyle.DropDownList, Width = 165 };
    private readonly ComboBox selection = new() { DropDownStyle = ComboBoxStyle.DropDownList, Width = 165 };
    private readonly CheckBox startup = new() { AutoSize = true, Text = Texts.Get("startup_label") };
    private readonly System.Windows.Forms.Timer refresh = new() { Interval = 1000 };
    private bool refreshing;

    internal SettingsForm(AppSettings settings, Action<AppSettings> save)
    {
        Text = $"{Program.AppName} · {Texts.Get("settings_title")}";
        FormBorderStyle = FormBorderStyle.FixedDialog;
        StartPosition = FormStartPosition.CenterScreen;
        AutoSize = true;
        AutoSizeMode = AutoSizeMode.GrowAndShrink;
        MaximizeBox = false;
        MinimizeBox = false;

        stop.Items.AddRange(BuildConfig.StopKeys);
        stop.SelectedItem = settings.StopShortcut;
        selection.Items.AddRange(BuildConfig.SelectionKeys.Select(modifier => Texts.Get("selection_shortcut", modifier))
            .ToArray());
        selection.SelectedIndex = Array.IndexOf(BuildConfig.SelectionKeys, settings.SelectionModifier);

        var panel = new TableLayoutPanel { AutoSize = true, ColumnCount = 2, Padding = new Padding(16) };
        panel.Controls.Add(new Label { AutoSize = true, Text = Texts.Get("stop_label"), Anchor = AnchorStyles.Left }, 0, 0);
        panel.Controls.Add(stop, 1, 0);
        panel.Controls.Add(new Label { AutoSize = true, Text = Texts.Get("selection_label"), Anchor = AnchorStyles.Left }, 0, 1);
        panel.Controls.Add(selection, 1, 1);
        panel.Controls.Add(startup, 0, 2);
        panel.SetColumnSpan(startup, 2);
        var apply = new Button { Text = Texts.Get("save"), AutoSize = true, Anchor = AnchorStyles.Right };
        panel.Controls.Add(apply, 1, 3);
        Controls.Add(panel);
        AcceptButton = apply;

        apply.Click += (_, _) =>
        {
            try
            {
                save(settings with
                {
                    StopShortcut = (string)stop.SelectedItem!,
                    SelectionModifier = BuildConfig.SelectionKeys[selection.SelectedIndex],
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
