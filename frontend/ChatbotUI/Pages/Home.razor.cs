using System;
using System.Net.Http;
using System.Net.Http.Json;
using System.Text.Json.Serialization;
using System.Threading.Tasks;
using Microsoft.AspNetCore.Components;
using Microsoft.Extensions.Logging;
using ChatbotUI.Services;

namespace ChatbotUI.Pages
{
    public partial class Home : ComponentBase
    {
        private MoodAnalytics? quickStats;
        private int moodSnapshot = 2;

        [Inject] public HttpClient Http { get; set; } = default!;
        [Inject] public UserSessionService Session { get; set; } = default!;
        [Inject] public ILogger<Home>? Logger { get; set; }

        private static readonly string[] MoodLabels = { "Drained", "Tender", "Steady", "Hopeful", "Bright" };
        private static readonly string[] MoodNotes =
        {
            "Let’s take it one gentle step at a time.",
            "Soft care may help right now—try a breathing pause.",
            "You’re balancing a lot with steadiness.",
            "Momentum is building—celebrate the small moves.",
            "Share the glow with a quick encouraging message."
        };

        private string CurrentMoodLabel => MoodLabels[Math.Clamp(moodSnapshot, 0, MoodLabels.Length - 1)];
        private string CurrentMoodNote => MoodNotes[Math.Clamp(moodSnapshot, 0, MoodNotes.Length - 1)];

        protected override async Task OnInitializedAsync()
        {
            await LoadQuickStats();
        }

        private async Task LoadQuickStats()
        {
            try
            {
                var uid = await Session.GetUserIdAsync();
                quickStats = await Http.GetFromJsonAsync<MoodAnalytics>($"/journal/mood-analytics?days=7&user_id={Uri.EscapeDataString(uid)}");
            }
            catch (Exception ex)
            {
                Logger?.LogError(ex, "Failed to load quick stats from backend");
            }
        }

        private string GetMoodTrend()
        {
            return string.IsNullOrWhiteSpace(quickStats?.MoodTrend) ? "Checking in gently" : quickStats.MoodTrend;
        }

        private string GetStreakDays()
        {
            return quickStats?.TotalEntries > 0 ? quickStats.TotalEntries.ToString() : "0";
        }

        private string DescribeAverageMood()
        {
            if (quickStats == null) return "Yet to be charted";

            return quickStats.AverageMood switch
            {
                < 3 => "Easing into calmer moments",
                < 6 => "Holding steady this week",
                < 8 => "Bright notes appearing",
                _ => "Feeling uplifted lately"
            };
        }

        public class MoodAnalytics
        {
            [JsonPropertyName("average_mood")] public double AverageMood { get; set; }
            [JsonPropertyName("total_entries")] public int TotalEntries { get; set; }
            [JsonPropertyName("mood_trend")] public string MoodTrend { get; set; } = string.Empty;
            [JsonPropertyName("highest_mood")] public int? HighestMood { get; set; }
            [JsonPropertyName("lowest_mood")] public int? LowestMood { get; set; }
            [JsonPropertyName("days_analyzed")] public int DaysAnalyzed { get; set; }
        }
    }
}
