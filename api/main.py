"""FastAPI microservice for mental health chatbot.

This service provides endpoints for .NET backend to call for AI-powered
mental health conversations using OpenAI.
"""

import os
import uuid
from typing import Dict
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from api.models import ChatMessage, ChatResponse, ConversationHistory, SessionRequest, HealthCheck
from models.nlp_model import MentalHealthChatbot

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Mental Health Chatbot Microservice",
    description="AI-powered mental health conversation service for .NET backend",
    version="1.0.0"
)

# Configure CORS for .NET backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5000,http://localhost:5001,https://localhost:5001").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory session storage (for production, use Redis or database)
sessions: Dict[str, MentalHealthChatbot] = {}
CURRENT_PROMPT_PATH = os.getenv("PROMPT_PATH", os.path.join("prompts", "mental_health_prompt.json"))


def get_or_create_session(session_id: str = None) -> tuple[str, MentalHealthChatbot]:
    """Get existing session or create new one."""
    if session_id and session_id in sessions:
        return session_id, sessions[session_id]
    
    # Create new session
    new_session_id = session_id or str(uuid.uuid4())
    sessions[new_session_id] = MentalHealthChatbot(prompt_path=CURRENT_PROMPT_PATH)
    return new_session_id, sessions[new_session_id]


@app.get("/", response_model=HealthCheck)
async def root():
    """Health check endpoint."""
    return HealthCheck(
        status="healthy",
        service="Mental Health Chatbot Microservice",
        version="1.0.0"
    )


@app.get("/health", response_model=HealthCheck)
async def health_check():
    """Detailed health check."""
    return HealthCheck(
        status="healthy",
        service="Mental Health Chatbot Microservice",
        version="1.0.0"
    )


@app.post("/api/chat", response_model=ChatResponse)
async def chat(message: ChatMessage):
    """
    Process a chat message and return AI response.
    
    .NET backend should call this endpoint with:
    - text: The user's message
    - session_id: (optional) For conversation continuity
    - temperature: (optional) Response creativity (0.0-2.0)
    
    Returns:
    - response: The chatbot's response
    - session_id: Session ID for next request
    """
    try:
        # Get or create session
        session_id, bot = get_or_create_session(message.session_id)
        
        # Generate response
        response = bot.respond(
            user_message=message.text,
            temperature=message.temperature or 0.7
        )
        
        return ChatResponse(
            response=response,
            session_id=session_id
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating response: {str(e)}")


@app.post("/api/chat/new-session", response_model=ChatResponse)
async def new_session_chat(message: ChatMessage):
    """
    Start a new conversation session.
    
    This creates a fresh session, ignoring any provided session_id.
    Use this when starting a completely new conversation.
    """
    try:
        # Force new session
        session_id = str(uuid.uuid4())
        sessions[session_id] = MentalHealthChatbot()
        bot = sessions[session_id]
        
        # Generate response
        response = bot.respond(
            user_message=message.text,
            temperature=message.temperature or 0.7
        )
        
        return ChatResponse(
            response=response,
            session_id=session_id
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating response: {str(e)}")


@app.get("/api/chat/history/{session_id}", response_model=ConversationHistory)
async def get_history(session_id: str):
    """
    Get conversation history for a session.
    
    .NET backend can call this to retrieve full conversation history.
    """
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    bot = sessions[session_id]
    history = bot.get_conversation_history()
    
    return ConversationHistory(
        session_id=session_id,
        messages=history
    )


@app.post("/api/chat/reset")
async def reset_session(request: SessionRequest):
    """
    Reset a conversation session while keeping the session ID.
    
    This clears conversation history but maintains the session.
    """
    if request.session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    bot = sessions[request.session_id]
    bot.reset(keep_tuning=True)
    
    return {"message": "Session reset successfully", "session_id": request.session_id}


@app.delete("/api/chat/session/{session_id}")
async def delete_session(session_id: str):
    """
    Delete a session completely.
    
    Use this for cleanup when user logs out or conversation ends.
    """
    if session_id in sessions:
        del sessions[session_id]
        return {"message": "Session deleted successfully"}
    
    raise HTTPException(status_code=404, detail="Session not found")


@app.get("/api/chat/sessions/count")
async def get_session_count():
    """Get number of active sessions (useful for monitoring)."""
    return {"active_sessions": len(sessions)}


@app.post("/api/prompt/reload")
async def reload_prompt(payload: dict | None = None):
    """Reload the system prompt from a file for all sessions.

    Body: { "path": "prompts/another_prompt.json" } (optional)
    If omitted, uses PROMPT_PATH env or default.
    """
    global CURRENT_PROMPT_PATH
    path = (payload or {}).get("path") if payload else None
    if path:
        CURRENT_PROMPT_PATH = path
    # Update existing sessions
    updated = 0
    for bot in sessions.values():
        if bot.set_prompt_from_path(CURRENT_PROMPT_PATH):
            updated += 1
    return {
        "status": "ok",
        "prompt_path": CURRENT_PROMPT_PATH,
        "sessions_updated": updated
    }


if __name__ == "__main__":
    import uvicorn
    
    # Run the microservice
    port = int(os.getenv("MICROSERVICE_PORT", 8000))
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info"
    )
