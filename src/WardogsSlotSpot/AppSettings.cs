using System.Text.Json;

namespace WardogsSlotSpot;

internal sealed record AppSettings(string StopShortcut, string SelectionModifier, Point? OverlayOffset)
{
    internal const string DataFolder = "WardogsSlotSpot";
    internal const string LogFile = "wardogsslotspot.log";

    internal static AppSettings Defaults { get; } = new(BuildConfig.StopKeys[0], BuildConfig.SelectionKeys[0], null);
    internal ClickTimingSettings ClickTiming { get; init; } = ClickTimingSettings.Defaults;

    internal static string ResolvePath(string appData)
    {
        string folder = Path.Combine(appData, DataFolder);
        Directory.CreateDirectory(folder);
        string current = Path.Combine(folder, "settings.json");
        if (!File.Exists(current))
        {
            string previous = Path.Combine(appData, "WDAutoJoin", "settings.json");
            if (!File.Exists(previous))
                previous = Path.Combine(appData, "WardogsClicker", "settings.json");
            if (File.Exists(previous))
                File.Copy(previous, current);
        }
        return current;
    }

    internal static AppSettings Load(string path)
    {
        if (!File.Exists(path))
            return Defaults;
        using var document = JsonDocument.Parse(File.ReadAllText(path));
        JsonElement root = document.RootElement;
        if (root.ValueKind != JsonValueKind.Object)
            throw new JsonException("Expected a settings object.");

        return new AppSettings(
            ReadChoice(root, "stop_shortcut", "activation", BuildConfig.StopKeys),
            ReadChoice(root, "selection_modifier", "learning", BuildConfig.SelectionKeys),
            ReadOffset(root))
        {
            ClickTiming = ReadClickTiming(root),
        };
    }

    private static ClickTimingSettings ReadClickTiming(JsonElement root)
    {
        if (!root.TryGetProperty("click_timing", out var value) || value.ValueKind != JsonValueKind.Object)
            return ClickTimingSettings.Defaults;

        return new ClickTimingSettings
        {
            Reaction = ReadRange(value, "reaction", ClickTimingSettings.Defaults.Reaction),
            Hold = ReadRange(value, "hold", ClickTimingSettings.Defaults.Hold, 1),
            Release = ReadRange(value, "release", ClickTimingSettings.Defaults.Release),
            Retry = ReadRange(value, "retry", ClickTimingSettings.Defaults.Retry, 1),
        };
    }

    private static DelayRange ReadRange(JsonElement root, string key, DelayRange fallback, int minimum = 0)
    {
        if (root.TryGetProperty(key, out var value) && value.ValueKind == JsonValueKind.Array
            && value.GetArrayLength() == 2
            && value[0].ValueKind == JsonValueKind.Number && value[0].TryGetInt32(out int from)
            && value[1].ValueKind == JsonValueKind.Number && value[1].TryGetInt32(out int to))
        {
            var range = new DelayRange(from, to);
            if (range.IsValid(minimum))
                return range;
        }
        return fallback;
    }

    private static string ReadChoice(JsonElement root, string key, string legacyKey, string[] choices)
    {
        if ((root.TryGetProperty(key, out var value) || root.TryGetProperty(legacyKey, out value))
            && value.ValueKind == JsonValueKind.String && value.GetString() is { } choice
            && choices.Contains(choice))
            return choice;
        return choices[0];
    }

    private static Point? ReadOffset(JsonElement root)
    {
        if (root.TryGetProperty("overlay_offset", out var value)
            && value.ValueKind == JsonValueKind.Array && value.GetArrayLength() == 2
            && value[0].ValueKind == JsonValueKind.Number && value[0].TryGetInt32(out int x)
            && value[1].ValueKind == JsonValueKind.Number && value[1].TryGetInt32(out int y))
            return new Point(x, y);
        return null;
    }

    internal void Save(string path)
    {
        if (!ClickTiming.IsValid)
            throw new ArgumentOutOfRangeException(nameof(ClickTiming));
        string temporary = Path.ChangeExtension(path, ".tmp");
        int[]? offset = OverlayOffset is { } point ? [point.X, point.Y] : null;
        string json = JsonSerializer.Serialize(new
        {
            stop_shortcut = StopShortcut,
            selection_modifier = SelectionModifier,
            overlay_offset = offset,
            click_timing = new
            {
                reaction = new[] { ClickTiming.Reaction.MinimumMs, ClickTiming.Reaction.MaximumMs },
                hold = new[] { ClickTiming.Hold.MinimumMs, ClickTiming.Hold.MaximumMs },
                release = new[] { ClickTiming.Release.MinimumMs, ClickTiming.Release.MaximumMs },
                retry = new[] { ClickTiming.Retry.MinimumMs, ClickTiming.Retry.MaximumMs },
            },
        });
        File.WriteAllText(temporary, json);
        File.Move(temporary, path, overwrite: true);
    }
}
