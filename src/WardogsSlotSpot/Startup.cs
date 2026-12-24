using Microsoft.Win32;
using System.Buffers.Binary;
#if STORE
using Windows.ApplicationModel;
#endif

namespace WardogsSlotSpot;

internal static class Startup
{
    internal readonly record struct Status(bool Enabled, bool CanChange);

    internal static async Task<Status> GetStatusAsync()
    {
#if STORE
        StartupTask task = await StartupTask.GetAsync("WardogsSlotSpotStartup");
        return PackagedStatus(task.State);
#else
        await Task.CompletedTask;
        return new Status(Enabled(), true);
#endif
    }

    internal static async Task SetEnabledAsync(bool enabled)
    {
#if STORE
        StartupTask task = await StartupTask.GetAsync("WardogsSlotSpotStartup");
        if (enabled)
            await task.RequestEnableAsync();
        else
            task.Disable();
#else
        await Task.CompletedTask;
        SetEnabled(enabled);
#endif
    }

#if STORE
    internal static Status PackagedStatus(StartupTaskState state) => new(
        state is StartupTaskState.Enabled or StartupTaskState.EnabledByPolicy,
        state is StartupTaskState.Enabled or StartupTaskState.Disabled);
#endif

    // Retain the original value name so Windows keeps the user's Startup Apps approval.
    private const string Name = "WDAutoJoin";
    private const string RunKey = @"Software\Microsoft\Windows\CurrentVersion\Run";
    private const string ApprovalKey = @"Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\Run";

    internal static bool Enabled() => IsEnabled(Read(RunKey), Read(ApprovalKey));

    internal static bool IsEnabled(object? registration, object? approval) =>
        registration is string { Length: > 0 } && (approval is not byte[] { Length: 12 } state || (state[0] & 1) == 0);

    internal static bool? InstallerChoice(string[] args) =>
#if STORE
        null;
#else
        args is ["--installer-startup=1"] ? true : args is ["--installer-startup="] ? false : null;
#endif

    internal static void SetEnabled(bool enabled)
    {
#if STORE
        throw new InvalidOperationException("Packaged apps must use StartupTask.");
#else
        bool registered = Read(RunKey) is string { Length: > 0 };
        if (!registered && !enabled)
            return;

        // Keep the Run registration when disabling so it remains visible in Windows Settings.
        using (RegistryKey approval = Registry.CurrentUser.CreateSubKey(ApprovalKey))
            approval.SetValue(Name, ApprovalData(enabled, DateTime.UtcNow.ToFileTimeUtc()), RegistryValueKind.Binary);
        if (!registered)
        {
            using RegistryKey run = Registry.CurrentUser.CreateSubKey(RunKey);
            run.SetValue(Name, $"\"{Application.ExecutablePath}\"", RegistryValueKind.String);
        }
#endif
    }

    internal static byte[] ApprovalData(bool enabled, long timestamp)
    {
        var data = new byte[12];
        BinaryPrimitives.WriteUInt32LittleEndian(data, enabled ? 2u : 3u);
        BinaryPrimitives.WriteInt64LittleEndian(data.AsSpan(4), enabled ? 0 : timestamp);
        return data;
    }

    private static object? Read(string key)
    {
        using RegistryKey? entry = Registry.CurrentUser.OpenSubKey(key);
        return entry?.GetValue(Name);
    }
}
