"""
Modular Journaling Component for Mental Health Chatbot
Provides journaling functionality with mood tracking and analytics
"""

from pydantic import BaseModel
from datetime import datetime, date, timedelta
from typing import List, Optional
import json
import os
from storage_sqlite import SQLiteJournalStorage


class JournalEntry(BaseModel):
    id: Optional[str] = None
    user_id: Optional[str] = None
    date: date
    content: str
    mood_rating: Optional[int] = None  # 1-10 scale
    tags: Optional[List[str]] = []
    created_at: Optional[datetime] = None


class JournalResponse(BaseModel):
    success: bool
    message: str
    entry: Optional[JournalEntry] = None


class JournalingService:
    def __init__(self, data_file: str = "journal_entries.json"):
        self.data_file = data_file
        self.storage = SQLiteJournalStorage()
        
    def load_entries(self) -> List[dict]:
        # Legacy JSON fallback (unused in new flow)
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r') as f:
                return json.load(f)
        return []
    
    def save_entries(self, entries: List[dict]) -> None:
        # Legacy JSON fallback
        with open(self.data_file, 'w') as f:
            json.dump(entries, f, default=str, indent=2)
    
    def add_entry(self, entry: JournalEntry, user_id: Optional[str] = None) -> JournalResponse:
        """Add a new journal entry"""
        try:
            uid = user_id or entry.user_id or "default"
            entry.user_id = uid
            # Serialize for storage
            stored = self.storage.add_entry(uid, {
                "date": entry.date.isoformat(),
                "content": entry.content,
                "mood_rating": entry.mood_rating,
                "tags": entry.tags,
            })
            entry.id = stored.get("id")
            entry.created_at = datetime.fromisoformat(stored.get("created_at"))
            
            return JournalResponse(
                success=True,
                message="Journal entry saved successfully",
                entry=entry
            )
        except Exception as e:
            return JournalResponse(
                success=False,
                message=f"Failed to save entry: {str(e)}"
            )
    
    def get_entries(
        self, 
        user_id: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        limit: int = 10
    ) -> List[dict]:
        """Retrieve journal entries with optional filtering"""
        uid = user_id or "default"
        return self.storage.get_entries(uid, start_date, end_date, limit)
    
    def delete_entry(self, entry_id: str, user_id: Optional[str] = None) -> dict:
        """Delete a journal entry by ID"""
        try:
            uid = user_id or "default"
            return self.storage.delete_entry(uid, entry_id)
        except Exception as e:
            return {"success": False, "message": f"Failed to delete entry: {str(e)}"}
    
    def get_mood_analytics(self, days: int = 30, user_id: Optional[str] = None) -> dict:
        """Get mood analytics for the specified time period"""
        try:
            uid = user_id or "default"
            entries = self.storage.get_all_for_user(uid)
            cutoff_date = datetime.now().date() - timedelta(days=days)
            
            recent_entries = [
                entry for entry in entries 
                if datetime.strptime(entry['date'], '%Y-%m-%d').date() >= cutoff_date
                and entry.get('mood_rating')
            ]
            
            if not recent_entries:
                return {"message": "No mood data available for the specified period"}
            
            moods = [entry['mood_rating'] for entry in recent_entries]
            avg_mood = sum(moods) / len(moods)
            
            # Calculate trend
            if len(moods) > 1:
                recent_moods = moods[-7:]  # Last 7 entries
                earlier_moods = moods[:-7] if len(moods) > 7 else moods[:len(moods)//2]
                
                if earlier_moods:
                    recent_avg = sum(recent_moods) / len(recent_moods)
                    earlier_avg = sum(earlier_moods) / len(earlier_moods)
                    
                    if recent_avg > earlier_avg + 0.5:
                        trend = "improving"
                    elif recent_avg < earlier_avg - 0.5:
                        trend = "declining"
                    else:
                        trend = "stable"
                else:
                    trend = "insufficient data"
            else:
                trend = "insufficient data"
            
            return {
                "average_mood": round(avg_mood, 2),
                "total_entries": len(recent_entries),
                "mood_trend": trend,
                "highest_mood": max(moods),
                "lowest_mood": min(moods),
                "days_analyzed": days
            }
            
        except Exception as e:
            return {"error": f"Failed to analyze mood data: {str(e)}"}
    
    def get_tags_summary(self, user_id: Optional[str] = None) -> dict:
        """Get summary of commonly used tags"""
        try:
            uid = user_id or "default"
            entries = self.storage.get_all_for_user(uid)
            tag_counts = {}
            
            for entry in entries:
                if entry.get('tags'):
                    for tag in entry['tags']:
                        tag_counts[tag] = tag_counts.get(tag, 0) + 1
            
            # Sort tags by frequency
            sorted_tags = sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)
            
            return {
                "total_unique_tags": len(tag_counts),
                "most_common_tags": sorted_tags[:10],
                "tag_usage": tag_counts
            }
        except Exception as e:
            return {"error": f"Failed to analyze tags: {str(e)}"}
    
    def search_entries(self, keyword: str, user_id: Optional[str] = None) -> List[dict]:
        """Search journal entries by keyword"""
        try:
            uid = user_id or "default"
            entries = self.storage.get_all_for_user(uid)
            matching_entries = []
            
            keyword_lower = keyword.lower()
            
            for entry in entries:
                # Search in content
                if keyword_lower in entry['content'].lower():
                    matching_entries.append(entry)
                    continue
                
                # Search in tags
                if entry.get('tags'):
                    for tag in entry['tags']:
                        if keyword_lower in tag.lower():
                            matching_entries.append(entry)
                            break
            
            # Sort by date (most recent first)
            matching_entries.sort(key=lambda x: x['date'], reverse=True)
            return matching_entries
            
        except Exception as e:
            return []
