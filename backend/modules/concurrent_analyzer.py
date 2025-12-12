"""
High-Performance Concurrent Mental Health Analysis Service
Handles multiple students simultaneously with parallel processing
"""

import asyncio
import aiofiles
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Optional, Tuple, Any
import json
from datetime import datetime, date
import time
from dataclasses import dataclass, asdict
from contextlib import asynccontextmanager
import logging

# Configure logging for performance monitoring
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class AnalysisResult:
    crisis_analysis: Dict[str, Any]
    support_plan: Dict[str, Any]
    mood_context: Dict[str, Any]
    processing_time_ms: float
    timestamp: str


class ConcurrentMentalHealthAnalyzer:
    def __init__(self, max_workers: int = 10):
        self.max_workers = max_workers
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.analysis_cache = {}
        self.cache_ttl = 300  # 5 minutes cache
        
        # Initialize services (will be injected)
        self.crisis_service = None
        self.support_service = None
        self.journal_service = None
        
    async def analyze_message_concurrent(self, 
                                       message: str, 
                                       user_id: Optional[str] = None,
                                       include_history: bool = True) -> AnalysisResult:
        """
        Perform concurrent analysis of user message across multiple dimensions
        """
        start_time = time.time()
        
        # Create cache key
        cache_key = f"{hash(message)}_{user_id}_{include_history}"
        
        # Check cache first
        if cache_key in self.analysis_cache:
            cached_result, timestamp = self.analysis_cache[cache_key]
            if time.time() - timestamp < self.cache_ttl:
                logger.info(f"Cache hit for message analysis: {time.time() - start_time:.3f}s")
                return cached_result
        
        try:
            # Run all analyses concurrently
            tasks = []
            
            # Task 1: Crisis detection (highest priority - runs first)
            crisis_task = asyncio.create_task(
                self._run_crisis_analysis(message)
            )
            tasks.append(("crisis", crisis_task))
            
            # Task 2: Get user history (if needed)
            if include_history and user_id:
                history_task = asyncio.create_task(
                    self._get_user_history_async(user_id)
                )
                tasks.append(("history", history_task))
            else:
                history_task = asyncio.create_task(
                    self._return_empty_history()
                )
                tasks.append(("history", history_task))
            
            # Wait for crisis analysis and history (needed for other tasks)
            crisis_result = await crisis_task
            history_result = await history_task
            
            # Task 3: Support triage (depends on crisis analysis)
            support_task = asyncio.create_task(
                self._run_support_analysis(message, crisis_result, history_result)
            )
            tasks.append(("support", support_task))
            
            # Task 4: Mood context analysis (can run in parallel)
            mood_task = asyncio.create_task(
                self._analyze_mood_context(message, history_result)
            )
            tasks.append(("mood", mood_task))
            
            # Task 5: Background analytics update (fire-and-forget)
            asyncio.create_task(
                self._update_background_analytics(user_id, message, crisis_result)
            )
            
            # Collect all results
            support_result = await support_task
            mood_result = await mood_task
            
            # Compile final result
            analysis_result = AnalysisResult(
                crisis_analysis=crisis_result,
                support_plan=support_result,
                mood_context=mood_result,
                processing_time_ms=round((time.time() - start_time) * 1000, 2),
                timestamp=datetime.now().isoformat()
            )
            
            # Cache the result
            self.analysis_cache[cache_key] = (analysis_result, time.time())
            
            logger.info(f"Concurrent analysis completed in {analysis_result.processing_time_ms}ms")
            return analysis_result
            
        except Exception as e:
            logger.error(f"Error in concurrent analysis: {str(e)}")
            # Return safe fallback
            return AnalysisResult(
                crisis_analysis={"risk_level": "unknown", "immediate_intervention_needed": False},
                support_plan={"support_need": "general_support", "immediate_actions": ["Take a deep breath"]},
                mood_context={"recent_mood": "unknown"},
                processing_time_ms=round((time.time() - start_time) * 1000, 2),
                timestamp=datetime.now().isoformat()
            )
    
    async def _run_crisis_analysis(self, message: str) -> Dict[str, Any]:
        """Run crisis detection in async context"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor, 
            self.crisis_service.analyze_message, 
            message
        )
    
    async def _get_user_history_async(self, user_id: str, limit: int = 10) -> List[dict]:
        """Get user history asynchronously"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor,
            self.journal_service.get_entries,
            None, None, limit  # start_date, end_date, limit
        )
    
    async def _return_empty_history(self) -> List[dict]:
        """Return empty history for anonymous users"""
        return []
    
    async def _run_support_analysis(self, message: str, crisis_analysis: dict, history: List[dict]) -> Dict[str, Any]:
        """Run support triage analysis"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor,
            self.support_service.triage_support_need,
            message, crisis_analysis, history
        )
    
    async def _analyze_mood_context(self, message: str, history: List[dict]) -> Dict[str, Any]:
        """Analyze mood patterns and context"""
        loop = asyncio.get_event_loop()
        
        def analyze_mood():
            # Extract mood patterns from history
            recent_moods = [entry.get('mood_rating', 5) for entry in history[:7] if entry.get('mood_rating')]
            
            if recent_moods:
                avg_mood = sum(recent_moods) / len(recent_moods)
                trend = "improving" if len(recent_moods) > 1 and recent_moods[-1] > recent_moods[0] else "stable"
            else:
                avg_mood = 5
                trend = "unknown"
            
            # Analyze message sentiment (simple keyword analysis)
            positive_words = ['good', 'happy', 'better', 'great', 'wonderful', 'excited', 'proud']
            negative_words = ['bad', 'sad', 'worse', 'terrible', 'awful', 'depressed', 'anxious', 'stressed']
            
            message_lower = message.lower()
            positive_count = sum(1 for word in positive_words if word in message_lower)
            negative_count = sum(1 for word in negative_words if word in message_lower)
            
            if positive_count > negative_count:
                message_sentiment = "positive"
            elif negative_count > positive_count:
                message_sentiment = "negative"
            else:
                message_sentiment = "neutral"
            
            return {
                "recent_average_mood": avg_mood,
                "mood_trend": trend,
                "message_sentiment": message_sentiment,
                "recent_entries_count": len(history),
                "needs_attention": avg_mood < 4 or negative_count > 2
            }
        
        return await loop.run_in_executor(self.executor, analyze_mood)
    
    async def _update_background_analytics(self, user_id: Optional[str], message: str, crisis_analysis: dict):
        """Update analytics in background without blocking response"""
        try:
            # This runs in background - doesn't block the main response
            if user_id and crisis_analysis.get("risk_level") != "low":
                # Log concerning interactions for follow-up
                analytics_data = {
                    "user_id": user_id,
                    "timestamp": datetime.now().isoformat(),
                    "risk_level": crisis_analysis.get("risk_level"),
                    "message_length": len(message),
                    "requires_followup": crisis_analysis.get("immediate_intervention_needed", False)
                }
                
                # Save to analytics file (in real app, this would be a database)
                async with aiofiles.open("analytics_log.jsonl", "a") as f:
                    await f.write(json.dumps(analytics_data) + "\n")
                    
        except Exception as e:
            logger.error(f"Background analytics error: {str(e)}")
    
    async def batch_analyze_messages(self, messages: List[Tuple[str, str]]) -> List[AnalysisResult]:
        """
        Process multiple messages concurrently (for high-load scenarios)
        """
        start_time = time.time()
        
        # Create tasks for all messages
        tasks = [
            self.analyze_message_concurrent(message, user_id)
            for message, user_id in messages
        ]
        
        # Process all concurrently with a semaphore to limit concurrent operations
        semaphore = asyncio.Semaphore(self.max_workers)
        
        async def bounded_analysis(task):
            async with semaphore:
                return await task
        
        # Wait for all to complete
        results = await asyncio.gather(*[bounded_analysis(task) for task in tasks])
        
        total_time = time.time() - start_time
        logger.info(f"Batch processed {len(messages)} messages in {total_time:.3f}s")
        
        return results
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get system performance statistics"""
        return {
            "cache_size": len(self.analysis_cache),
            "max_workers": self.max_workers,
            "active_threads": self.executor._threads,
            "cache_hit_rate": "calculated_from_logs"  # Would be implemented with proper metrics
        }
    
    async def cleanup(self):
        """Cleanup resources"""
        self.executor.shutdown(wait=True)
        self.analysis_cache.clear()


# Singleton instance
concurrent_analyzer = ConcurrentMentalHealthAnalyzer()


# Context manager for performance monitoring
@asynccontextmanager
async def performance_monitor(operation_name: str):
    start_time = time.time()
    try:
        yield
    finally:
        end_time = time.time()
        logger.info(f"{operation_name} completed in {(end_time - start_time) * 1000:.2f}ms")