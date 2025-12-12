# Mental Health Chatbot Microservice

## Quick Start

### Start the FastAPI Microservice
```powershell
# Using conda environment
C:\Users\arsal\anaconda3\envs\mental_health_env\python.exe api/main.py

# Or using uvicorn directly
C:\Users\arsal\anaconda3\envs\mental_health_env\python.exe -m uvicorn api.main:app --reload --port 8000
```

The service will run on: `http://localhost:8000`

### View API Documentation
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints for .NET Backend

### 1. Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "Mental Health Chatbot Microservice",
  "version": "1.0.0"
}
```

---

### 2. Send Chat Message
```http
POST /api/chat
```

**Request Body:**
```json
{
  "text": "I'm feeling anxious",
  "session_id": "optional-uuid",
  "temperature": 0.7
}
```

**Response:**
```json
{
  "response": "It's completely normal to feel anxious...",
  "session_id": "uuid-for-this-conversation"
}
```

**Use this session_id in subsequent requests to maintain conversation context!**

---

### 3. Start New Session
```http
POST /api/chat/new-session
```

Forces a new conversation session (ignores any provided session_id).

---

### 4. Get Conversation History
```http
GET /api/chat/history/{session_id}
```

**Response:**
```json
{
  "session_id": "uuid",
  "messages": [
    {"role": "system", "content": "You are a compassionate..."},
    {"role": "user", "content": "I'm feeling anxious"},
    {"role": "assistant", "content": "It's completely normal..."}
  ]
}
```

---

### 5. Reset Session
```http
POST /api/chat/reset
```

**Request Body:**
```json
{
  "session_id": "uuid"
}
```

Clears conversation history but keeps the session.

---

### 6. Delete Session
```http
DELETE /api/chat/session/{session_id}
```

Completely removes the session (cleanup on logout).

---

## .NET Integration Example

### Install Required Packages (C#)
```bash
dotnet add package System.Net.Http.Json
```

### C# Code Example
```csharp
using System.Net.Http.Json;

public class MentalHealthChatService
{
    private readonly HttpClient _httpClient;
    private const string BaseUrl = "http://localhost:8000";
    
    public MentalHealthChatService(HttpClient httpClient)
    {
        _httpClient = httpClient;
        _httpClient.BaseAddress = new Uri(BaseUrl);
    }
    
    public async Task<ChatResponse> SendMessageAsync(string message, string sessionId = null)
    {
        var request = new ChatMessage 
        { 
            Text = message,
            SessionId = sessionId,
            Temperature = 0.7f
        };
        
        var response = await _httpClient.PostAsJsonAsync("/api/chat", request);
        response.EnsureSuccessStatusCode();
        
        return await response.Content.ReadFromJsonAsync<ChatResponse>();
    }
    
    public async Task<ConversationHistory> GetHistoryAsync(string sessionId)
    {
        return await _httpClient.GetFromJsonAsync<ConversationHistory>(
            $"/api/chat/history/{sessionId}"
        );
    }
}

// Models
public record ChatMessage(string Text, string? SessionId = null, float Temperature = 0.7f);
public record ChatResponse(string Response, string SessionId);
public record ConversationHistory(string SessionId, List<Message> Messages);
public record Message(string Role, string Content);
```

### Register in .NET Startup/Program.cs
```csharp
builder.Services.AddHttpClient<MentalHealthChatService>();
```

### Use in Controller/Service
```csharp
public class ChatController : ControllerBase
{
    private readonly MentalHealthChatService _chatService;
    
    public ChatController(MentalHealthChatService chatService)
    {
        _chatService = chatService;
    }
    
    [HttpPost("api/mental-health/chat")]
    public async Task<IActionResult> Chat([FromBody] UserMessage message)
    {
        var response = await _chatService.SendMessageAsync(
            message.Text,
            message.SessionId
        );
        
        return Ok(response);
    }
}
```

## Configuration

### Environment Variables (.env)
```env
OPENAI_API_KEY=your-api-key-here
OPENAI_MODEL=gpt-4o-mini
MICROSERVICE_PORT=8000
CORS_ORIGINS=http://localhost:5000,http://localhost:5001,https://localhost:5001
```

### CORS Configuration
Update `CORS_ORIGINS` in .env to match your .NET backend URLs.

## Testing

### Test the Service
```powershell
# Install requests if needed
C:\Users\arsal\anaconda3\envs\mental_health_env\python.exe -m pip install requests

# Run test suite
C:\Users\arsal\anaconda3\envs\mental_health_env\python.exe test_microservice.py
```

### Manual Testing with curl
```bash
# Health check
curl http://localhost:8000/health

# Send message
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"text":"I am feeling anxious"}'
```

## Production Considerations

1. **Session Storage**: Currently in-memory. For production, use:
   - Redis for distributed sessions
   - Database for persistence
   
2. **Authentication**: Add API key validation between .NET and Python service

3. **Rate Limiting**: Implement rate limiting to prevent abuse

4. **Monitoring**: Add logging and metrics (Prometheus, Application Insights)

5. **Deployment**: 
   - Docker container
   - Azure Container Apps
   - AWS Lambda/ECS
