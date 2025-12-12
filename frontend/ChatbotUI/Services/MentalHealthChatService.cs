using System.Net.Http.Json;
using System.Text.Json.Serialization;

namespace ChatbotUI.Services;

/// <summary>
/// Service for communicating with the Python FastAPI mental health chatbot microservice
/// </summary>
public class MentalHealthChatService
{
    private readonly HttpClient _httpClient;

    public MentalHealthChatService(HttpClient httpClient)
    {
        // BaseAddress is configured in Program.cs from appsettings.json
        _httpClient = httpClient;
    }

    /// <summary>
    /// Send a message to the chatbot and get a response
    /// </summary>
    public async Task<ChatResponse?> SendMessageAsync(string message, string? sessionId = null, float temperature = 0.7f)
    {
        var request = new ChatRequest
        {
            Text = message,
            SessionId = sessionId,
            Temperature = temperature
        };

        try
        {
            var response = await _httpClient.PostAsJsonAsync("/api/chat", request);
            response.EnsureSuccessStatusCode();
            return await response.Content.ReadFromJsonAsync<ChatResponse>();
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Error sending message: {ex.Message}");
            return null;
        }
    }

    /// <summary>
    /// Start a new conversation session
    /// </summary>
    public async Task<ChatResponse?> StartNewSessionAsync(string message, float temperature = 0.7f)
    {
        var request = new ChatRequest
        {
            Text = message,
            Temperature = temperature
        };

        try
        {
            var response = await _httpClient.PostAsJsonAsync("/api/chat/new-session", request);
            response.EnsureSuccessStatusCode();
            return await response.Content.ReadFromJsonAsync<ChatResponse>();
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Error starting new session: {ex.Message}");
            return null;
        }
    }

    /// <summary>
    /// Get conversation history for a session
    /// </summary>
    public async Task<ConversationHistory?> GetHistoryAsync(string sessionId)
    {
        try
        {
            return await _httpClient.GetFromJsonAsync<ConversationHistory>($"/api/chat/history/{sessionId}");
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Error getting history: {ex.Message}");
            return null;
        }
    }

    /// <summary>
    /// Reset a conversation session
    /// </summary>
    public async Task<bool> ResetSessionAsync(string sessionId)
    {
        try
        {
            var request = new SessionRequest { SessionId = sessionId };
            var response = await _httpClient.PostAsJsonAsync("/api/chat/reset", request);
            return response.IsSuccessStatusCode;
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Error resetting session: {ex.Message}");
            return false;
        }
    }

    /// <summary>
    /// Delete a session
    /// </summary>
    public async Task<bool> DeleteSessionAsync(string sessionId)
    {
        try
        {
            var response = await _httpClient.DeleteAsync($"/api/chat/session/{sessionId}");
            return response.IsSuccessStatusCode;
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Error deleting session: {ex.Message}");
            return false;
        }
    }

    /// <summary>
    /// Check if the microservice is healthy
    /// </summary>
    public async Task<bool> IsServiceHealthyAsync()
    {
        try
        {
            var response = await _httpClient.GetAsync("/health");
            return response.IsSuccessStatusCode;
        }
        catch
        {
            return false;
        }
    }
}

// Request/Response Models

public class ChatRequest
{
    [JsonPropertyName("text")]
    public string Text { get; set; } = string.Empty;

    [JsonPropertyName("session_id")]
    public string? SessionId { get; set; }

    [JsonPropertyName("temperature")]
    public float Temperature { get; set; } = 0.7f;
}

public class ChatResponse
{
    [JsonPropertyName("response")]
    public string Response { get; set; } = string.Empty;

    [JsonPropertyName("session_id")]
    public string SessionId { get; set; } = string.Empty;
}

public class ConversationHistory
{
    [JsonPropertyName("session_id")]
    public string SessionId { get; set; } = string.Empty;

    [JsonPropertyName("messages")]
    public List<ChatMessage> Messages { get; set; } = new();
}

public class ChatMessage
{
    [JsonPropertyName("role")]
    public string Role { get; set; } = string.Empty;

    [JsonPropertyName("content")]
    public string Content { get; set; } = string.Empty;
}

public class SessionRequest
{
    [JsonPropertyName("session_id")]
    public string SessionId { get; set; } = string.Empty;
}
