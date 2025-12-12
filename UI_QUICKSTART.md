# Responsive Mental Health Chat UI - Quick Start

Tip: Single-Point Run (recommended)

Use the unified runner to start backend, API and the Blazor UI together:

```
scripts/run-all.ps1   # or double‑click scripts/run-all.bat
```

It creates `.venv`, installs requirements, and starts:
- Backend on http://localhost:8000
- API on http://localhost:8010
- Blazor UI on https://localhost:5001/

## What's Created

✅ **C# Service** (`Services/MentalHealthChatService.cs`)
   - Connects Blazor to Python FastAPI microservice
   - Methods: SendMessageAsync, GetHistoryAsync, ResetSessionAsync

✅ **Responsive Chat Page** (`Pages/ChatResponsive.razor`)
   - Modern, mobile-first design
   - Real-time messaging
   - Session management
   - Quick starter messages

✅ **Modern CSS** (`wwwroot/css/chat-responsive.css`)
   - Gradient headers
   - Smooth animations
   - Dark mode support
   - Mobile responsive (down to 320px)

✅ **JavaScript Helpers** (`wwwroot/js/chat-helper.js`)
   - Auto-scroll to bottom
   - Text area auto-resize

## How to Run

### 1. Make Sure FastAPI is Running
The Python microservice should be running on `http://localhost:8000`

```powershell
# If not already running:
& "C:\Users\arsal\anaconda3\envs\mental_health_env\python.exe" -m uvicorn api.main:app --reload --port 8000
```

### 2. Run the Blazor App
```powershell
cd frontend\ChatbotUI
dotnet run
```

### 3. Open in Browser
Navigate to: `https://localhost:5001/chat-responsive`

## Features

### 🎨 Modern UI
- Gradient purple header
- Smooth message animations
- Typing indicator
- Avatar icons for user/bot

### 📱 Fully Responsive
- Desktop (1200px+)
- Tablet (768px - 1199px)
- Mobile (320px - 767px)

### 💬 Chat Features
- Quick starter messages
- Session persistence
- New conversation button
- Connection status indicator
- Enter to send (Shift+Enter for new line)
- Auto-scroll to new messages

### 🎯 Quick Starters
Pre-configured messages users can click:
- "I'm feeling anxious"
- "I need someone to talk to"
- "I'm stressed about work"
- "I can't sleep well"

## Architecture

```
Blazor Frontend (Port 5001)
        ↓
MentalHealthChatService.cs
        ↓ HTTP
FastAPI Microservice (Port 8000)
        ↓
OpenAI Chat (models/nlp_model.py)
        ↓
OpenAI API
```

## Customization

### Change Colors
Edit `wwwroot/css/chat-responsive.css`:
```css
:root {
    --primary-color: #667eea;  /* Change this */
    --secondary-color: #764ba2; /* Change this */
}
```

### Add More Quick Starters
Edit `Pages/ChatResponsive.razor`, find the `starter-buttons` section and add:
```razor
<button class="starter-btn" @onclick='() => SendQuickMessage("Your message")'>
    <i class="bi bi-icon-name"></i> Your text
</button>
```

### Change API URL
Edit `Services/MentalHealthChatService.cs`:
```csharp
_baseUrl = "http://your-api-url:port";
```

## Troubleshooting

### "Disconnected" Status
- Check if FastAPI is running on port 8000
- Check CORS settings in `api/main.py`
- Verify .env has OPENAI_API_KEY

### Messages Not Sending
- Open browser console (F12) for errors
- Check FastAPI terminal for errors
- Verify OpenAI API key is valid

### Styling Issues
- Make sure Bootstrap Icons is loaded
- Check browser console for CSS errors
- Clear browser cache (Ctrl+Shift+R)

## Next Steps

1. ✅ Test the responsive design on different screen sizes
2. Add user authentication
3. Save chat history to database
4. Add voice input/output
5. Implement file upload for journal entries
6. Add sentiment analysis visualization

## Support

The chat interface is fully functional and connected to your FastAPI microservice!

Access the responsive chat at:
**https://localhost:5001/chat-responsive**
