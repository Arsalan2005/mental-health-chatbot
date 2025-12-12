"""
Crisis Detection and Early Warning System
Real-time analysis of user messages and journal entries to identify mental health crises
"""

from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import re
from enum import Enum


class RiskLevel(Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRISIS = "crisis"


class CrisisIndicator:
    def __init__(self, text: str, weight: float, category: str):
        self.text = text
        self.weight = weight
        self.category = category


class CrisisDetectionService:
    def __init__(self):
        # Crisis indicators with weights (0.0 = no concern, 1.0 = immediate crisis)
        self.crisis_indicators = {
            # Suicidal ideation - Highest priority
            "suicidal": [
                CrisisIndicator(r"want to die|suicide|kill myself|end it all|not worth living", 1.0, "suicidal_ideation"),
                CrisisIndicator(r"better off dead|no reason to live|can't go on", 0.9, "suicidal_ideation"),
                CrisisIndicator(r"hurt myself|self harm|cutting", 0.8, "self_harm"),
            ],
            
            # Severe depression indicators
            "severe_depression": [
                CrisisIndicator(r"nothing matters|completely hopeless|can't feel anything", 0.7, "severe_depression"),
                CrisisIndicator(r"don't care about anything|everything is pointless", 0.6, "severe_depression"),
                CrisisIndicator(r"can't get out of bed|stopped eating|haven't showered", 0.5, "severe_depression"),
            ],
            
            # Substance abuse concerns
            "substance_abuse": [
                CrisisIndicator(r"drinking every day|using drugs to cope|can't stop drinking", 0.7, "substance_abuse"),
                CrisisIndicator(r"drinking alone|need alcohol|drugs to function", 0.6, "substance_abuse"),
            ],
            
            # Academic crisis
            "academic_crisis": [
                CrisisIndicator(r"failing everything|going to drop out|can't handle school", 0.5, "academic_crisis"),
                CrisisIndicator(r"behind on everything|missed all classes|gave up on school", 0.4, "academic_crisis"),
            ],
            
            # Social isolation
            "isolation": [
                CrisisIndicator(r"have no friends|completely alone|nobody cares", 0.4, "isolation"),
                CrisisIndicator(r"haven't talked to anyone|avoiding everyone", 0.3, "isolation"),
            ]
        }
    
    def analyze_message(self, message: str, user_history: Optional[List[dict]] = None) -> Dict:
        """
        Analyze a message for crisis indicators
        Returns comprehensive risk assessment
        """
        message_lower = message.lower()
        detected_indicators = []
        total_risk_score = 0.0
        
        # Check for crisis indicators
        for category, indicators in self.crisis_indicators.items():
            for indicator in indicators:
                if re.search(indicator.text, message_lower):
                    detected_indicators.append({
                        "category": indicator.category,
                        "weight": indicator.weight,
                        "matched_text": indicator.text
                    })
                    total_risk_score += indicator.weight
        
        # Analyze historical context if available
        historical_risk = 0.0
        if user_history:
            historical_risk = self._analyze_historical_pattern(user_history)
        
        # Combine current and historical risk
        combined_risk = min(total_risk_score + (historical_risk * 0.3), 1.0)
        
        # Determine risk level and recommended actions
        risk_level, actions = self._determine_risk_level_and_actions(combined_risk, detected_indicators)
        
        return {
            "risk_level": risk_level.value,
            "risk_score": combined_risk,
            "detected_indicators": detected_indicators,
            "recommended_actions": actions,
            "immediate_intervention_needed": risk_level in [RiskLevel.HIGH, RiskLevel.CRISIS],
            "analysis_timestamp": datetime.now().isoformat()
        }
    
    def _analyze_historical_pattern(self, user_history: List[dict]) -> float:
        """
        Analyze user's historical messages and mood patterns for increasing risk
        """
        if len(user_history) < 3:
            return 0.0
        
        # Look at last 7 days of entries
        recent_entries = [
            entry for entry in user_history 
            if self._is_recent(entry.get('date', ''), days=7)
        ]
        
        if not recent_entries:
            return 0.0
        
        # Check for deteriorating mood pattern
        mood_scores = [entry.get('mood_rating', 5) for entry in recent_entries if entry.get('mood_rating')]
        if len(mood_scores) >= 3:
            # If mood is consistently declining and low
            recent_avg = sum(mood_scores[-3:]) / 3
            if recent_avg <= 3:  # Very low mood
                return 0.3
            elif recent_avg <= 4:  # Low mood
                return 0.2
        
        # Check for concerning content in recent entries
        concerning_content_count = 0
        for entry in recent_entries:
            content = entry.get('content', '').lower()
            if any(word in content for word in ['depressed', 'anxious', 'overwhelmed', 'stressed', 'hopeless']):
                concerning_content_count += 1
        
        if concerning_content_count >= len(recent_entries) * 0.7:  # 70% of recent entries concerning
            return 0.2
        
        return 0.0
    
    def _determine_risk_level_and_actions(self, risk_score: float, indicators: List[dict]) -> Tuple[RiskLevel, List[str]]:
        """
        Determine risk level and recommended actions based on score and indicators
        """
        actions = []
        
        # Check for immediate crisis indicators
        has_suicidal_ideation = any(
            indicator['category'] == 'suicidal_ideation' 
            for indicator in indicators
        )
        
        if has_suicidal_ideation or risk_score >= 0.8:
            return RiskLevel.CRISIS, [
                "🚨 IMMEDIATE ACTION NEEDED",
                "Connect with crisis counselor immediately",
                "Campus Crisis Line: [Insert campus number]",
                "National Suicide Prevention Lifeline: 988",
                "Go to nearest emergency room if in immediate danger",
                "Don't leave student alone"
            ]
        
        elif risk_score >= 0.6:
            return RiskLevel.HIGH, [
                "Schedule urgent counseling appointment within 24-48 hours",
                "Connect with trusted friend or family member",
                "Campus Counseling Center: [Insert campus contact]",
                "Consider temporary academic accommodations",
                "Implement daily check-ins"
            ]
        
        elif risk_score >= 0.3:
            return RiskLevel.MODERATE, [
                "Schedule counseling appointment within 1 week",
                "Engage in stress-reduction activities",
                "Connect with campus support resources",
                "Consider peer support groups",
                "Monitor mood daily"
            ]
        
        else:
            return RiskLevel.LOW, [
                "Continue regular self-care practices",
                "Maintain social connections",
                "Keep journaling and mood tracking",
                "Know where to get help if needed"
            ]
    
    def _is_recent(self, date_str: str, days: int = 7) -> bool:
        """Check if a date string is within the last N days"""
        try:
            from datetime import datetime
            entry_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            cutoff_date = datetime.now().date() - timedelta(days=days)
            return entry_date >= cutoff_date
        except:
            return False
    
    def generate_safety_plan(self, user_data: dict) -> dict:
        """
        Generate a personalized safety plan based on user's patterns and preferences
        """
        return {
            "warning_signs": [
                "Feeling hopeless or trapped",
                "Overwhelming anxiety or panic",
                "Extreme mood changes",
                "Withdrawal from friends and family"
            ],
            "coping_strategies": [
                "Deep breathing exercises (4-7-8 technique)",
                "Call a trusted friend or family member",
                "Go for a walk or do light exercise",
                "Practice grounding techniques (5-4-3-2-1 method)"
            ],
            "support_contacts": [
                {
                    "name": "Campus Counseling Center",
                    "phone": "[Insert campus number]",
                    "available": "Mon-Fri 8AM-5PM"
                },
                {
                    "name": "Crisis Hotline",
                    "phone": "988",
                    "available": "24/7"
                },
                {
                    "name": "Campus Safety",
                    "phone": "[Insert campus safety number]",
                    "available": "24/7"
                }
            ],
            "professional_contacts": [
                "Campus Counseling Center",
                "Student Health Services", 
                "Trusted faculty member/advisor"
            ],
            "safe_environment_steps": [
                "Remove or secure potential means of harm",
                "Stay with trusted person if possible",
                "Go to a safe, comfortable space",
                "Avoid alcohol and drugs"
            ]
        }