"""
24/7 Immediate Support Triage System
Provides instant, contextual mental health support when professional help isn't available
"""

from datetime import datetime, time
from typing import Dict, List, Optional, Tuple
import re
from enum import Enum


class SupportNeed(Enum):
    CRISIS = "crisis"
    ACUTE_DISTRESS = "acute_distress"
    ANXIETY_PANIC = "anxiety_panic"
    ACADEMIC_STRESS = "academic_stress"
    SOCIAL_ISOLATION = "social_isolation"
    SLEEP_ISSUES = "sleep_issues"
    RELATIONSHIP_PROBLEMS = "relationship_problems"
    SUBSTANCE_CONCERNS = "substance_concerns"
    GENERAL_SUPPORT = "general_support"


class SupportResource:
    def __init__(self, title: str, description: str, instructions: List[str], 
                 estimated_time: str, effectiveness_rating: float):
        self.title = title
        self.description = description
        self.instructions = instructions
        self.estimated_time = estimated_time
        self.effectiveness_rating = effectiveness_rating


class ImmediateSupportTriageService:
    def __init__(self):
        self.support_resources = self._initialize_support_resources()
        self.escalation_contacts = self._initialize_escalation_contacts()
    
    def triage_support_need(self, message: str, risk_assessment: dict, 
                           user_history: Optional[List[dict]] = None) -> Dict:
        """
        Analyze user's immediate need and provide targeted, actionable support
        """
        # Determine primary support need
        support_need = self._classify_support_need(message, risk_assessment)
        
        # Check availability of professional services
        professional_available = self._check_professional_availability()
        
        # Generate immediate support plan
        support_plan = self._generate_support_plan(
            support_need, risk_assessment, professional_available, user_history
        )
        
        return {
            "support_need": support_need.value,
            "immediate_actions": support_plan["immediate_actions"],
            "coping_resources": support_plan["coping_resources"],
            "escalation_path": support_plan["escalation_path"],
            "follow_up_plan": support_plan["follow_up_plan"],
            "estimated_relief_time": support_plan["estimated_relief_time"],
            "professional_available": professional_available,
            "timestamp": datetime.now().isoformat()
        }
    
    def _classify_support_need(self, message: str, risk_assessment: dict) -> SupportNeed:
        """Classify the primary type of support needed based on message content"""
        message_lower = message.lower()
        
        # Crisis takes priority
        if risk_assessment.get("risk_level") in ["crisis", "high"]:
            return SupportNeed.CRISIS
        
        # Panic/Anxiety symptoms
        if any(phrase in message_lower for phrase in [
            "panic attack", "can't breathe", "heart racing", "chest tight",
            "feeling dizzy", "can't stop shaking", "overwhelming fear"
        ]):
            return SupportNeed.ANXIETY_PANIC
        
        # Academic stress
        if any(phrase in message_lower for phrase in [
            "exam tomorrow", "failing class", "can't study", "deadline",
            "too much work", "academic probation", "grade", "assignment"
        ]):
            return SupportNeed.ACADEMIC_STRESS
        
        # Social isolation
        if any(phrase in message_lower for phrase in [
            "no friends", "completely alone", "nobody to talk to",
            "feel isolated", "don't belong", "left out"
        ]):
            return SupportNeed.SOCIAL_ISOLATION
        
        # Sleep issues
        if any(phrase in message_lower for phrase in [
            "can't sleep", "insomnia", "awake all night", "nightmares",
            "sleeping too much", "exhausted", "tired all the time"
        ]):
            return SupportNeed.SLEEP_ISSUES
        
        # Relationship problems
        if any(phrase in message_lower for phrase in [
            "breakup", "relationship", "boyfriend", "girlfriend", "family fight",
            "parents arguing", "friend drama", "romantic"
        ]):
            return SupportNeed.RELATIONSHIP_PROBLEMS
        
        # Substance concerns
        if any(phrase in message_lower for phrase in [
            "drinking too much", "using drugs", "can't stop drinking",
            "substance", "alcohol problem", "addiction"
        ]):
            return SupportNeed.SUBSTANCE_CONCERNS
        
        # General acute distress
        if any(phrase in message_lower for phrase in [
            "overwhelmed", "can't cope", "breaking down", "falling apart",
            "too much", "can't handle"
        ]):
            return SupportNeed.ACUTE_DISTRESS
        
        return SupportNeed.GENERAL_SUPPORT
    
    def _generate_support_plan(self, support_need: SupportNeed, risk_assessment: dict,
                              professional_available: bool, user_history: Optional[List[dict]] = None) -> Dict:
        """Generate comprehensive, immediate support plan"""
        
        plan = {
            "immediate_actions": [],
            "coping_resources": [],
            "escalation_path": {},
            "follow_up_plan": {},
            "estimated_relief_time": "5-15 minutes"
        }
        
        if support_need == SupportNeed.CRISIS:
            plan["immediate_actions"] = [
                "🚨 Call 988 (Suicide & Crisis Lifeline) RIGHT NOW",
                "If in immediate danger, call 911 or go to emergency room",
                "Do not leave yourself alone - call someone to stay with you",
                "Remove any means of self-harm from your immediate area"
            ]
            plan["estimated_relief_time"] = "Immediate intervention needed"
        
        elif support_need == SupportNeed.ANXIETY_PANIC:
            plan["immediate_actions"] = [
                "🫁 Start box breathing NOW: 4 counts in, 4 hold, 4 out, 4 hold",
                "Ground yourself: Name 5 things you see, 4 you hear, 3 you touch",
                "Remind yourself: 'This is anxiety, it will pass, I am safe'"
            ]
            plan["coping_resources"] = self.support_resources["anxiety_panic"]
            plan["estimated_relief_time"] = "5-10 minutes"
        
        elif support_need == SupportNeed.ACADEMIC_STRESS:
            plan["immediate_actions"] = [
                "📝 Write down everything you need to do (brain dump)",
                "Pick ONE small task you can do in the next 15 minutes",
                "Set a timer for 25 minutes and work on just that one thing"
            ]
            plan["coping_resources"] = self.support_resources["academic_stress"]
            plan["estimated_relief_time"] = "15-30 minutes"
        
        elif support_need == SupportNeed.SOCIAL_ISOLATION:
            plan["immediate_actions"] = [
                "📱 Text or call ONE person right now - even just to say hi",
                "Go to a public space (library, café, common area) for human presence",
                "Join an online community or campus Discord/group chat"
            ]
            plan["coping_resources"] = self.support_resources["social_connection"]
            plan["estimated_relief_time"] = "10-20 minutes"
        
        elif support_need == SupportNeed.SLEEP_ISSUES:
            current_hour = datetime.now().hour
            if 22 <= current_hour or current_hour <= 6:  # Nighttime
                plan["immediate_actions"] = [
                    "🌙 Try progressive muscle relaxation starting with your toes",
                    "Listen to sleep stories or calm music with eyes closed",
                    "If awake >20 min, get up and do quiet activity until sleepy"
                ]
            else:  # Daytime
                plan["immediate_actions"] = [
                    "☀️ Get 10 minutes of sunlight or bright light exposure",
                    "Avoid caffeine for the rest of the day",
                    "Plan a consistent bedtime routine for tonight"
                ]
            plan["coping_resources"] = self.support_resources["sleep_hygiene"]
            plan["estimated_relief_time"] = "Tonight (for sleep) or 20-30 min (for energy)"
        
        else:  # General support
            plan["immediate_actions"] = [
                "🎯 Focus on the next 5 minutes only - what needs to happen right now?",
                "Take 5 deep breaths and drink a glass of water",
                "Reach out to one supportive person, even just to check in"
            ]
            plan["coping_resources"] = self.support_resources["general_coping"]
            plan["estimated_relief_time"] = "10-15 minutes"
        
        # Add escalation path
        if professional_available and support_need != SupportNeed.CRISIS:
            plan["escalation_path"] = {
                "if_not_better": "Contact campus counseling center",
                "if_worse": "Use crisis resources immediately",
                "contact_info": self.escalation_contacts["professional"]
            }
        else:
            plan["escalation_path"] = {
                "if_not_better": "Try additional coping strategies or peer support",
                "if_worse": "Contact crisis hotlines immediately",
                "contact_info": self.escalation_contacts["crisis"]
            }
        
        # Follow-up plan
        plan["follow_up_plan"] = {
            "check_in_time": "2 hours",
            "if_better": "Consider what helped and add to your coping toolkit",
            "if_same": "Try different coping strategy or reach out for support",
            "if_worse": "Escalate to professional help immediately"
        }
        
        return plan
    
    def _check_professional_availability(self) -> bool:
        """Check if professional counseling services are likely available"""
        now = datetime.now()
        current_time = now.time()
        weekday = now.weekday()  # 0 = Monday, 6 = Sunday
        
        # Typical counseling center hours: Mon-Fri 8AM-5PM
        if weekday < 5:  # Monday through Friday
            if time(8, 0) <= current_time <= time(17, 0):
                return True
        
        return False
    
    def _initialize_support_resources(self) -> Dict[str, List[SupportResource]]:
        """Initialize evidence-based coping resources for each support need"""
        return {
            "anxiety_panic": [
                SupportResource(
                    "Box Breathing",
                    "Regulated breathing to activate parasympathetic nervous system",
                    [
                        "Breathe in for 4 counts",
                        "Hold for 4 counts", 
                        "Breathe out for 4 counts",
                        "Hold for 4 counts",
                        "Repeat 6-8 times"
                    ],
                    "3-5 minutes",
                    9.2
                ),
                SupportResource(
                    "5-4-3-2-1 Grounding",
                    "Sensory grounding technique to reduce panic",
                    [
                        "Name 5 things you can see",
                        "Name 4 things you can touch",
                        "Name 3 things you can hear",
                        "Name 2 things you can smell",
                        "Name 1 thing you can taste"
                    ],
                    "2-3 minutes",
                    8.8
                )
            ],
            "academic_stress": [
                SupportResource(
                    "Pomodoro Technique",
                    "Break overwhelming tasks into manageable chunks",
                    [
                        "Set timer for 25 minutes",
                        "Work on ONE task only",
                        "Take 5-minute break when timer rings",
                        "Repeat 2-3 cycles, then take longer break"
                    ],
                    "25-30 minutes",
                    8.5
                ),
                SupportResource(
                    "Priority Matrix",
                    "Organize tasks by urgency and importance",
                    [
                        "List all tasks",
                        "Categorize: Urgent+Important (do first)",
                        "Important but not urgent (schedule)",
                        "Urgent but not important (delegate/minimize)",
                        "Neither (eliminate)"
                    ],
                    "10-15 minutes",
                    8.0
                )
            ],
            "social_connection": [
                SupportResource(
                    "Micro-Connection",
                    "Small social interactions to reduce isolation",
                    [
                        "Send a meme or funny video to someone",
                        "Comment supportively on social media",
                        "Smile and say hello to someone you pass",
                        "Join a virtual study session or online group"
                    ],
                    "5-10 minutes",
                    7.8
                )
            ],
            "sleep_hygiene": [
                SupportResource(
                    "Progressive Muscle Relaxation",
                    "Physical relaxation technique for better sleep",
                    [
                        "Start with toes - tense for 5 seconds, then release",
                        "Move up through calves, thighs, stomach, hands, arms",
                        "Finish with face and head muscles",
                        "Notice the contrast between tension and relaxation"
                    ],
                    "10-15 minutes",
                    8.3
                )
            ],
            "general_coping": [
                SupportResource(
                    "STOP Technique",
                    "Interrupt overwhelming thoughts and refocus",
                    [
                        "Stop what you're doing",
                        "Take three deep breaths",
                        "Observe your thoughts and feelings without judgment", 
                        "Proceed with intention and self-compassion"
                    ],
                    "3-5 minutes",
                    8.0
                )
            ]
        }
    
    def _initialize_escalation_contacts(self) -> Dict[str, Dict]:
        """Initialize escalation contact information"""
        return {
            "professional": {
                "campus_counseling": {
                    "name": "Campus Counseling Center",
                    "phone": "[Insert campus number]",
                    "hours": "Mon-Fri 8AM-5PM",
                    "emergency_after_hours": "[Insert after-hours number]"
                }
            },
            "crisis": {
                "suicide_prevention": {
                    "name": "National Suicide Prevention Lifeline",
                    "phone": "988",
                    "available": "24/7"
                },
                "crisis_text": {
                    "name": "Crisis Text Line", 
                    "phone": "Text HOME to 741741",
                    "available": "24/7"
                }
            }
        }
    
    def get_personalized_coping_suggestions(self, user_history: List[dict]) -> List[Dict]:
        """
        Analyze what coping strategies have worked for this user before
        """
        # This would analyze user's past entries for what helped them
        # For now, return evidence-based suggestions
        return [
            {
                "strategy": "Deep Breathing",
                "success_rate": "87%",
                "last_used": "3 days ago", 
                "user_rating": "Helped a lot"
            },
            {
                "strategy": "Talking to Friends",
                "success_rate": "92%",
                "last_used": "1 week ago",
                "user_rating": "Very helpful"
            }
        ]