from fastapi import FastAPI, Query, HTTPException, BackgroundTasks, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from datetime import date, datetime
from typing import List, Optional, Dict, Any
import asyncio
import json
import os
import sys
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Add modules directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))

from journaling import JournalEntry, JournalResponse, JournalingService
from crisis_detection import CrisisDetectionService
from immediate_support import ImmediateSupportTriageService
from concurrent_analyzer import ConcurrentMentalHealthAnalyzer, concurrent_analyzer, performance_monitor

app = FastAPI(title="Mental Health Assistant API", version="2.0.0")

# Allow requests from Blazor frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
journal_service = JournalingService()
crisis_service = CrisisDetectionService()
support_triage_service = ImmediateSupportTriageService()

# Inject services into concurrent analyzer
concurrent_analyzer.crisis_service = crisis_service
concurrent_analyzer.support_service = support_triage_service
concurrent_analyzer.journal_service = journal_service

# WebSocket connection manager for real-time communication
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info(f"Client {client_id} connected via WebSocket")

    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            logger.info(f"Client {client_id} disconnected")

    async def send_personal_message(self, message: dict, client_id: str):
        if client_id in self.active_connections:
            try:
                await self.active_connections[client_id].send_text(json.dumps(message))
            except:
                # Connection closed, remove it
                self.disconnect(client_id)

    async def broadcast(self, message: dict):
        disconnected = []
        for client_id, connection in self.active_connections.items():
            try:
                await connection.send_text(json.dumps(message))
            except:
                disconnected.append(client_id)
        
        # Clean up disconnected clients
        for client_id in disconnected:
            self.disconnect(client_id)

manager = ConnectionManager()

@app.get("/")
def root():
    return {"message": "Server is running fine."}

@app.get("/chat")
async def chat(message: str = Query(...), user_id: Optional[str] = None):
    """
    High-performance concurrent chat endpoint with sub-second responses
    """
    async with performance_monitor("chat_analysis"):
        try:
            # Use concurrent analyzer for parallel processing
            analysis_result = await concurrent_analyzer.analyze_message_concurrent(
                message=message,
                user_id=user_id,
                include_history=True
            )
            
            # Generate response based on analysis
            if analysis_result.crisis_analysis.get("immediate_intervention_needed"):
                response = await generate_crisis_response_async(analysis_result.crisis_analysis)
            else:
                response = await generate_supportive_response_async(
                    message, analysis_result
                )
            
            return {
                "reply": response,
                "risk_assessment": analysis_result.crisis_analysis,
                "support_plan": analysis_result.support_plan,
                "mood_context": analysis_result.mood_context,
                "immediate_help_needed": analysis_result.crisis_analysis.get("immediate_intervention_needed", False),
                "processing_time_ms": analysis_result.processing_time_ms,
                "timestamp": analysis_result.timestamp
            }
            
        except Exception as e:
            logger.error(f"Chat error: {str(e)}")
            return {
                "reply": f"I'm here to listen. You said: {message}. How are you feeling today?",
                "error": "temporary_issue",
                "processing_time_ms": 0
            }

async def generate_crisis_response_async(crisis_analysis: dict) -> str:
    """Generate immediate crisis intervention response"""
    if crisis_analysis["risk_level"] == "crisis":
        return """🚨 I'm very concerned about what you've shared. Your safety is the most important thing right now.

IMMEDIATE RESOURCES:
• National Suicide Prevention Lifeline: 988 (24/7)
• Crisis Text Line: Text HOME to 741741
• Campus Counseling Emergency Line: [Your campus number]

Please reach out to one of these resources right now. If you're in immediate danger, please go to your nearest emergency room or call 911.

You matter, and there are people who want to help. You don't have to go through this alone."""

    elif crisis_analysis["risk_level"] == "high":
        return """I can hear that you're going through a really difficult time right now. What you're feeling is valid, and I want you to know that help is available.

RECOMMENDED NEXT STEPS:
• Contact your campus counseling center within the next 24-48 hours
• Reach out to a trusted friend, family member, or mentor
• Consider these immediate coping strategies:
  - Deep breathing (4 counts in, 7 counts hold, 8 counts out)
  - Go somewhere safe and comfortable
  - Stay connected with supportive people

Campus Counseling: [Insert campus contact]
Would you like help creating a safety plan or connecting with resources?"""

    else:
        return """I notice you might be struggling with some difficult feelings. It's brave of you to reach out and share what's on your mind.

Some things that might help right now:
• Remember that difficult feelings are temporary
• Try some grounding techniques (name 5 things you can see, 4 you can hear, etc.)
• Consider reaching out to someone you trust
• Know that campus counseling is available if you want to talk to someone

How can I best support you right now?"""


async def get_crisis_resources_data() -> dict:
    """Get crisis resources for WebSocket responses"""
    return {
        "emergency_contacts": [
            {"name": "National Suicide Prevention Lifeline", "phone": "988", "available": "24/7"},
            {"name": "Crisis Text Line", "phone": "Text HOME to 741741", "available": "24/7"},
            {"name": "Campus Counseling", "phone": "[Campus Number]", "available": "Mon-Fri 8AM-5PM"}
        ],
        "immediate_actions": [
            "Call 988 immediately",
            "Go to nearest emergency room if in immediate danger",
            "Contact a trusted friend or family member"
        ]
    }

# Performance Monitoring Endpoint
@app.get("/system/performance")
async def get_system_performance():
    """Get real-time system performance metrics"""
    return {
        "analyzer_stats": concurrent_analyzer.get_performance_stats(),
        "active_websocket_connections": len(manager.active_connections),
        "server_timestamp": datetime.now().isoformat(),
        "version": "2.0.0 - Concurrent Architecture"
    }
WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from datetime import date, datetime
from typing import List, Optional, Dict, Any
import asyncio
import json
import os
import sys
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Add modules directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))

from journaling import JournalEntry, JournalResponse, JournalingService
from crisis_detection import CrisisDetectionService
from immediate_support import ImmediateSupportTriageService
from concurrent_analyzer import ConcurrentMentalHealthAnalyzer, concurrent_analyzer, performance_monitor

app = FastAPI(title="Mental Health Assistant API", version="2.0.0")

# Allow requests from Blazor frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
journal_service = JournalingService()
crisis_service = CrisisDetectionService()
support_triage_service = ImmediateSupportTriageService()

# Inject services into concurrent analyzer
concurrent_analyzer.crisis_service = crisis_service
concurrent_analyzer.support_service = support_triage_service
concurrent_analyzer.journal_service = journal_service

# WebSocket connection manager for real-time communication
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info(f"Client {client_id} connected via WebSocket")

    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            logger.info(f"Client {client_id} disconnected")

    async def send_personal_message(self, message: dict, client_id: str):
        if client_id in self.active_connections:
            try:
                await self.active_connections[client_id].send_text(json.dumps(message))
            except:
                # Connection closed, remove it
                self.disconnect(client_id)

    async def broadcast(self, message: dict):
        disconnected = []
        for client_id, connection in self.active_connections.items():
            try:
                await connection.send_text(json.dumps(message))
            except:
                disconnected.append(client_id)
        
        # Clean up disconnected clients
        for client_id in disconnected:
            self.disconnect(client_id)

manager = ConnectionManager()

@app.get("/")
def root():
    return {"message": "Server is running fine."}

@app.get("/chat")
async def chat(message: str = Query(...), user_id: Optional[str] = None):
    """
    High-performance concurrent chat endpoint with sub-second responses
    """
    async with performance_monitor("chat_analysis"):
        try:
            # Use concurrent analyzer for parallel processing
            analysis_result = await concurrent_analyzer.analyze_message_concurrent(
                message=message,
                user_id=user_id,
                include_history=True
            )
            
            # Generate response based on analysis
            if analysis_result.crisis_analysis.get("immediate_intervention_needed"):
                response = await generate_crisis_response_async(analysis_result.crisis_analysis)
            else:
                response = await generate_supportive_response_async(
                    message, analysis_result
                )
            
            return {
                "reply": response,
                "risk_assessment": analysis_result.crisis_analysis,
                "support_plan": analysis_result.support_plan,
                "mood_context": analysis_result.mood_context,
                "immediate_help_needed": analysis_result.crisis_analysis.get("immediate_intervention_needed", False),
                "processing_time_ms": analysis_result.processing_time_ms,
                "timestamp": analysis_result.timestamp
            }
            
        except Exception as e:
            logger.error(f"Chat error: {str(e)}")
            return {
                "reply": f"I'm here to listen. You said: {message}. How are you feeling today?",
                "error": "temporary_issue",
                "processing_time_ms": 0
            }

async def generate_crisis_response_async(crisis_analysis: dict) -> str:
    """Generate immediate crisis intervention response"""
    if crisis_analysis["risk_level"] == "crisis":
        return """🚨 I'm very concerned about what you've shared. Your safety is the most important thing right now.

IMMEDIATE RESOURCES:
• National Suicide Prevention Lifeline: 988 (24/7)
• Crisis Text Line: Text HOME to 741741
• Campus Counseling Emergency Line: [Your campus number]

Please reach out to one of these resources right now. If you're in immediate danger, please go to your nearest emergency room or call 911.

You matter, and there are people who want to help. You don't have to go through this alone."""

    elif crisis_analysis["risk_level"] == "high":
        return """I can hear that you're going through a really difficult time right now. What you're feeling is valid, and I want you to know that help is available.

RECOMMENDED NEXT STEPS:
• Contact your campus counseling center within the next 24-48 hours
• Reach out to a trusted friend, family member, or mentor
• Consider these immediate coping strategies:
  - Deep breathing (4 counts in, 7 counts hold, 8 counts out)
  - Go somewhere safe and comfortable
  - Stay connected with supportive people

Campus Counseling: [Insert campus contact]
Would you like help creating a safety plan or connecting with resources?"""

    else:
        return """I notice you might be struggling with some difficult feelings. It's brave of you to reach out and share what's on your mind.

Some things that might help right now:
• Remember that difficult feelings are temporary
• Try some grounding techniques (name 5 things you can see, 4 you can hear, etc.)
• Consider reaching out to someone you trust
• Know that campus counseling is available if you want to talk to someone

How can I best support you right now?"""


SCREENING_PHQ_KEYWORDS = ("phq-9", "phq9", "phq 9", "phq questionnaire")
SCREENING_GAD_KEYWORDS = ("gad-7", "gad7", "gad 7", "anxiety screener")
CBT_KEYWORDS = ("cbt", "reframe", "negative thought", "thought pattern", "cognitive distortion")
DISTRESS_KEYWORDS = ("overwhelmed", "can't do this", "worthless", "fail", "hopeless", "tired of this")
CRISIS_KEYWORDS = ("suicidal", "end it", "self harm", "hurt myself")
GREETING_KEYWORDS = ("hi", "hello", "hey", "good morning", "good evening")


def detect_intent(message_lower: str) -> str:
    if any(keyword in message_lower for keyword in SCREENING_PHQ_KEYWORDS):
        return "phq9"
    if any(keyword in message_lower for keyword in SCREENING_GAD_KEYWORDS):
        return "gad7"
    if any(keyword in message_lower for keyword in CRISIS_KEYWORDS):
        return "crisis_language"
    if any(keyword in message_lower for keyword in DISTRESS_KEYWORDS):
        return "distress"
    if any(keyword in message_lower for keyword in CBT_KEYWORDS):
        return "cbt"
    stripped = message_lower.strip()
    if stripped in GREETING_KEYWORDS or any(stripped.startswith(prefix) for prefix in GREETING_KEYWORDS):
        return "greeting"
    if "thank" in message_lower:
        return "gratitude"
    return "general"


def build_screening_response(intent: str, mood_context: str) -> str:
    label = "PHQ-9" if intent == "phq9" else "GAD-7"
    return (
        f"{mood_context}It sounds like you want to walk through the {label}. "
        "It is an informational check-in, not a diagnosis. Is it okay if we take it one question at a time? (Yes/No)"
    )


def build_cbt_response(mood_context: str) -> str:
    return (
        f"{mood_context}Let's try a gentle CBT reframe together:\n"
        "1. What is the automatic thought that popped up?\n"
        "2. Which facts support it and which ones push against it?\n"
        "3. How could we restate it in a more balanced way?\n"
        "4. Pick one small action that matches that balanced thought.\n"
        "Would it help to jot the thought down first?"
    )


def build_distress_response(mood_context: str) -> str:
    return (
        f"{mood_context}I hear how intense this feels. Many students hit moments like this, and you do not have to carry it alone. "
        "Would it help to name the heaviest part, or plan one caring step for the next hour?"
    )


def build_general_response(message_lower: str, mood_context: str) -> str:
    if any(word in message_lower for word in ["exam", "test", "study", "grade", "academic"]):
        return (
            f"{mood_context}Academic pressure can stack up fast, especially near exams. "
            "What is one manageable step today, and how can you give yourself a short break afterward?"
        )
    if any(word in message_lower for word in ["friend", "social", "lonely", "alone", "relationship"]):
        return (
            f"{mood_context}Connections shape so much of campus life. "
            "It sounds like staying connected feels tricky right now. Have you been able to reach out to someone supportive?"
        )
    if any(word in message_lower for word in ["family", "home", "parents"]):
        return (
            f"{mood_context}Family dynamics can stir up a lot. "
            "How are you looking after yourself while you navigate what is happening at home?"
        )
    if any(word in message_lower for word in ["anxious", "anxiety", "worried", "panic"]):
        return (
            f"{mood_context}Anxiety can feel intense. "
            "Would it help to try the 5-4-3-2-1 senses exercise, or write down the main worry so we can untangle it?"
        )
    if any(word in message_lower for word in ["sad", "depressed", "down", "hopeless"]):
        return (
            f"{mood_context}Sharing heavy feelings takes courage. "
            "Has anything small brought a bit of ease lately, or is there someone you could text just to say hi?"
        )
    return (
        f"{mood_context}I'm glad you reached out. "
        "What part feels most urgent to unpack, and what kind of support would feel helpful right now?"
    )


def render_immediate_actions(support_plan: dict) -> str:
    steps = support_plan.get("immediate_actions", [])[:2]
    if not steps:
        return ""
    result = "\n\nTry this next:\n" + "\n".join(f"- {action}" for action in steps)
    relief = support_plan.get("estimated_relief_time")
    if relief:
        result += f"\n\nOften helps within {relief}."
    return result


async def generate_supportive_response_async(message: str, analysis_result) -> str:
    """Generate contextual, supportive response based on concurrent analysis"""

    mood_context_data = analysis_result.mood_context
    support_plan = analysis_result.support_plan

    avg_mood = mood_context_data.get("recent_average_mood", 5)
    if avg_mood <= 3:
        mood_context = "I notice your recent mood has been quite low. "
    elif avg_mood <= 4:
        mood_context = "Your recent mood has been on the lower side. "
    else:
        mood_context = ""

    message_lower = message.lower()
    message_sentiment = mood_context_data.get("message_sentiment", "neutral")

    if message_sentiment == "negative" and mood_context_data.get("needs_attention"):
        mood_context += "It sounds like things have been heavy lately. "

    intent = detect_intent(message_lower)

    if intent == "greeting":
        base_response = f"{mood_context}Hi there, how are you feeling right now and what would feel most helpful to talk through?"
    elif intent == "phq9":
        return build_screening_response(intent, mood_context)
    elif intent == "gad7":
        return build_screening_response(intent, mood_context)
    elif intent == "cbt":
        base_response = build_cbt_response(mood_context)
    elif intent in {"distress", "crisis_language"}:
        base_response = build_distress_response(mood_context)
    elif intent == "gratitude":
        base_response = f"{mood_context}You're very welcome. I'm here with you; what feels like the next thing to explore?"
    else:
        base_response = build_general_response(message_lower, mood_context)

    if support_plan and support_plan.get("immediate_actions") and intent not in {"phq9", "gad7"}:
        base_response += render_immediate_actions(support_plan)

    return base_response + " Let me know what kind of support would feel right."


# Journaling endpoints
@app.post("/journal/add", response_model=JournalResponse)
def add_journal_entry(entry: JournalEntry, user_id: Optional[str] = None):
    try:
        return journal_service.add_entry(entry, user_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/journal/entries", response_model=List[JournalEntry])
def get_journal_entries(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    limit: int = 10,
    user_id: Optional[str] = None
):
    try:
        return journal_service.get_entries(user_id, start_date, end_date, limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/journal/mood-analytics")
def get_mood_analytics(days: int = 30, user_id: Optional[str] = None):
    try:
        return journal_service.get_mood_analytics(days, user_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/journal/entry/{entry_id}")
def delete_journal_entry(entry_id: str, user_id: Optional[str] = None):
    try:
        return journal_service.delete_entry(entry_id, user_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/journal/tags")
def get_journal_tags(user_id: Optional[str] = None):
    try:
        return journal_service.get_tags_summary(user_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/journal/search")
def search_journal_entries(keyword: str = Query(...), user_id: Optional[str] = None):
    try:
        return journal_service.search_entries(keyword, user_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Crisis Detection and Safety Endpoints
@app.post("/crisis/analyze")
def analyze_crisis_risk(message: str):
    """Analyze a message for crisis indicators"""
    try:
        recent_entries = journal_service.get_entries(limit=10)
        crisis_analysis = crisis_service.analyze_message(message, recent_entries)
        return crisis_analysis
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/crisis/safety-plan")
def get_safety_plan():
    """Get personalized safety plan"""
    try:
        safety_plan = crisis_service.generate_safety_plan({})
        return safety_plan
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/crisis/resources")
def get_crisis_resources():
    """Get immediate crisis resources and contacts"""
    return {
        "emergency_contacts": [
            {
                "name": "National Suicide Prevention Lifeline",
                "phone": "988",
                "text": "Available 24/7 for anyone in suicidal crisis or emotional distress",
                "available": "24/7"
            },
            {
                "name": "Crisis Text Line",
                "phone": "Text HOME to 741741",
                "text": "Free, 24/7 support for those in crisis",
                "available": "24/7"
            },
            {
                "name": "Campus Counseling Center",
                "phone": "[Insert your campus number]",
                "text": "Professional counseling services for students",
                "available": "Mon-Fri 8AM-5PM"
            }
        ],
        "immediate_strategies": [
            {
                "title": "Grounding Technique (5-4-3-2-1)",
                "description": "Name 5 things you see, 4 you can touch, 3 you hear, 2 you smell, 1 you taste"
            },
            {
                "title": "Deep Breathing",
                "description": "Breathe in for 4 counts, hold for 7, exhale for 8. Repeat 3-4 times"
            },
            {
                "title": "Reach Out",
                "description": "Call a trusted friend, family member, or counselor immediately"
            }
        ],
        "safety_reminders": [
            "You are not alone in this",
            "These feelings are temporary, even when they feel permanent",
            "Seeking help is a sign of strength, not weakness",
            "Your life has value and meaning"
        ]
    }


# Immediate Support Triage Endpoints
@app.post("/support/triage")
def get_immediate_support(message: str, include_history: bool = True):
    """Get immediate, contextual support based on current need"""
    try:
        crisis_analysis = crisis_service.analyze_message(message)
        recent_entries = journal_service.get_entries(limit=10) if include_history else []
        support_plan = support_triage_service.triage_support_need(
            message, crisis_analysis, recent_entries
        )
        return support_plan
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/support/coping-toolkit")
def get_personalized_coping_toolkit():
    """Get personalized coping strategies based on user's history"""
    try:
        recent_entries = journal_service.get_entries(limit=20)
        suggestions = support_triage_service.get_personalized_coping_suggestions(recent_entries)

        return {
            "personalized_strategies": suggestions,
            "emergency_techniques": [
                {
                    "name": "Box Breathing",
                    "description": "4-4-4-4 breathing pattern",
                    "when_to_use": "Anxiety, panic, overwhelming stress",
                    "effectiveness": "9.2/10"
                },
                {
                    "name": "5-4-3-2-1 Grounding",
                    "description": "Sensory grounding technique",
                    "when_to_use": "Panic attacks, dissociation, racing thoughts",
                    "effectiveness": "8.8/10"
                },
                {
                    "name": "STOP Technique",
                    "description": "Stop, Take a breath, Observe, Proceed",
                    "when_to_use": "Overwhelming emotions, impulsive urges",
                    "effectiveness": "8.0/10"
                }
            ],
            "professional_backup": {
                "campus_counseling": "Available Mon-Fri 8AM-5PM",
                "crisis_line": "988 - Available 24/7",
                "text_support": "Text HOME to 741741"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/support/check-availability")
def check_professional_availability():
    """Check if professional mental health services are currently available"""
    try:
        is_available = support_triage_service._check_professional_availability()

        return {
            "professional_services_available": is_available,
            "current_time": datetime.now().isoformat(),
            "alternative_resources": {
                "crisis_hotline": "988 - Always available",
                "crisis_text": "Text HOME to 741741",
                "peer_support": "Online support groups and forums",
                "self_help": "Immediate coping strategies available in app"
            },
            "next_available": "Monday 8:00 AM" if not is_available else "Now"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



# WebSocket Endpoints for Real-time Communication
@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    """
    WebSocket endpoint for real-time chat communication
    Provides instant responses and live support
    """
    await manager.connect(websocket, client_id)
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            message = message_data.get("message", "")
            message_type = message_data.get("type", "chat")
            
            if message_type == "chat":
                # Process chat message with concurrent analysis
                async with performance_monitor(f"websocket_chat_{client_id}"):
                    analysis_result = await concurrent_analyzer.analyze_message_concurrent(
                        message=message,
                        user_id=client_id,
                        include_history=True
                    )
                    
                    # Generate response
                    if analysis_result.crisis_analysis.get("immediate_intervention_needed"):
                        response = await generate_crisis_response_async(analysis_result.crisis_analysis)
                        
                        # Send immediate crisis alert to client
                        await manager.send_personal_message({
                            "type": "crisis_alert",
                            "message": "Crisis intervention needed",
                            "resources": await get_crisis_resources_data()
                        }, client_id)
                        
                    else:
                        response = await generate_supportive_response_async(message, analysis_result)
                    
                    # Send response back to client
                    await manager.send_personal_message({
                        "type": "chat_response",
                        "reply": response,
                        "risk_assessment": analysis_result.crisis_analysis,
                        "support_plan": analysis_result.support_plan,
                        "mood_context": analysis_result.mood_context,
                        "processing_time_ms": analysis_result.processing_time_ms,
                        "timestamp": analysis_result.timestamp
                    }, client_id)
            
            elif message_type == "heartbeat":
                # Respond to heartbeat to keep connection alive
                await manager.send_personal_message({
                    "type": "heartbeat_response",
                    "timestamp": datetime.now().isoformat()
                }, client_id)
                
    except WebSocketDisconnect:
        manager.disconnect(client_id)
    except Exception as e:
        logger.error(f"WebSocket error for client {client_id}: {str(e)}")
        manager.disconnect(client_id)

async def get_crisis_resources_data() -> dict:
    """Get crisis resources for WebSocket responses"""
    return {
        "emergency_contacts": [
            {"name": "National Suicide Prevention Lifeline", "phone": "988", "available": "24/7"},
            {"name": "Crisis Text Line", "phone": "Text HOME to 741741", "available": "24/7"},
            {"name": "Campus Counseling", "phone": "[Campus Number]", "available": "Mon-Fri 8AM-5PM"}
        ],
        "immediate_actions": [
            "Call 988 immediately",
            "Go to nearest emergency room if in immediate danger",
            "Contact a trusted friend or family member"
        ]
    }

# Performance Monitoring Endpoint
@app.get("/system/performance")
async def get_system_performance():
    """Get real-time system performance metrics"""
    return {
        "analyzer_stats": concurrent_analyzer.get_performance_stats(),
        "active_websocket_connections": len(manager.active_connections),
        "server_timestamp": datetime.now().isoformat(),
        "version": "2.0.0 - Concurrent Architecture"
    }
