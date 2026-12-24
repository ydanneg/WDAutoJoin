namespace WardogsSlotSpot;

internal static class Program
{
    internal const string AppName = "WARDOGS SlotSpot";

    private static readonly string AppData = Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData);

    [STAThread]
    private static int Main(string[] args)
    {
        try
        {
            if (Startup.InstallerChoice(args) is { } enabled)
            {
                Startup.SetEnabled(enabled);
                return 0;
            }

            // Share the mutex name with older releases and sign-in launches.
            using var instance = new Mutex(false, @"Local\WDAutoJoin", out bool created);
            if (!created)
                return 0;

            ApplicationConfiguration.Initialize();
            Application.SetUnhandledExceptionMode(UnhandledExceptionMode.ThrowException);
            bool captureBanner = args.Contains("--capture-banner", StringComparer.OrdinalIgnoreCase);
            using var app = new TrayApp(AppSettings.ResolvePath(AppData), captureBanner);
            app.Start();
            Application.Run(app);
            return 0;
        }
        catch (Exception error)
        {
            Log(error);
            if (Startup.InstallerChoice(args) is null)
                MessageBox.Show(Texts.Get("application_error", error.Message), AppName,
                    MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
    }

    internal static void Log(Exception error)
    {
        try
        {
            string folder = Path.Combine(AppData, AppSettings.DataFolder);
            Directory.CreateDirectory(folder);
            File.AppendAllText(Path.Combine(folder, AppSettings.LogFile),
                $"{DateTimeOffset.Now:u} {error}{Environment.NewLine}");
        }
        catch (IOException) { }
        catch (UnauthorizedAccessException) { }
    }
}
